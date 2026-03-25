package processor

import (
	"bufio"
	"context"
	"fmt"
	"io"
	"log"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	"yt-clipper-worker/internal/config"
	"yt-clipper-worker/internal/job"
)

type Processor struct {
	cfg        *config.Config
	queue      *job.QueueManager
	workers    int
	mu         sync.Mutex
	running    map[string]bool
}

var downloadPercentPattern = regexp.MustCompile(`(\d+(?:\.\d+)?)%`)

func NewProcessor(cfg *config.Config, queue *job.QueueManager) *Processor {
	return &Processor{
		cfg:     cfg,
		queue:   queue,
		workers: cfg.Concurrency,
		running: make(map[string]bool),
	}
}

func (p *Processor) Start(ctx context.Context) error {
	log.Printf("Starting processor with %d workers", p.workers)

	var wg sync.WaitGroup
	for i := 0; i < p.workers; i++ {
		wg.Add(1)
		go func(workerID int) {
			defer wg.Done()
			p.workerLoop(ctx, workerID)
		}(i)
	}

	wg.Wait()
	return nil
}

func (p *Processor) workerLoop(ctx context.Context, workerID int) {
	log.Printf("Worker %d started", workerID)

	for {
		select {
		case <-ctx.Done():
			log.Printf("Worker %d stopping", workerID)
			return
		default:
			p.processNextJob(ctx, workerID)
		}
	}
}

func (p *Processor) processNextJob(ctx context.Context, workerID int) {
	clipJob, err := p.queue.DequeueJob(ctx)
	if err != nil {
		log.Printf("Worker %d: error dequeuing job: %v", workerID, err)
		time.Sleep(time.Second)
		return
	}

	if clipJob == nil {
		return
	}

	p.mu.Lock()
	if p.running[clipJob.JobID] {
		p.mu.Unlock()
		return
	}
	p.running[clipJob.JobID] = true
	p.mu.Unlock()

	log.Printf("Worker %d: processing job %s", workerID, clipJob.JobID)

	p.persistProgress(ctx, clipJob, job.StatusValidating, 5)

	if err := p.queue.UpdateJobStatus(ctx, clipJob); err != nil {
		log.Printf("Worker %d: failed to persist validating status for job %s: %v", workerID, clipJob.JobID, err)
	}

	updatedJob, artifact, err := p.processJob(ctx, clipJob)
	if err != nil {
		log.Printf("Worker %d: error processing job %s: %v", workerID, clipJob.JobID, err)
		updatedJob.Status = job.StatusFailed
		updatedJob.FailureMessage = err.Error()
	}

	if artifact != nil {
		p.queue.StoreArtifact(ctx, artifact)
	}

	updatedJob.UpdatedAt = time.Now()
	p.queue.UpdateJobStatus(ctx, updatedJob)

	p.mu.Lock()
	delete(p.running, clipJob.JobID)
	p.mu.Unlock()

	log.Printf("Worker %d: job %s finished with status %s", workerID, updatedJob.JobID, updatedJob.Status)
}

func (p *Processor) processJob(ctx context.Context, clipJob *job.ClipJob) (*job.ClipJob, *job.ClipArtifact, error) {
	storageRoot := p.cfg.StorageRoot
	outputRoot := p.cfg.OutputRoot

	jobDir := filepath.Join(storageRoot, "jobs", clipJob.JobID)
	if err := os.MkdirAll(jobDir, 0755); err != nil {
		return nil, nil, fmt.Errorf("failed to create job dir: %w", err)
	}

	outputDir := filepath.Join(outputRoot, clipJob.JobID)
	if err := os.MkdirAll(outputDir, 0755); err != nil {
		return nil, nil, fmt.Errorf("failed to create output dir: %w", err)
	}

	p.persistProgress(ctx, clipJob, job.StatusDownloading, 8)

	videoPath, subtitlePath, err := p.downloadVideo(
		ctx,
		clipJob.SourceURL,
		filepath.Join(storageRoot, "sources", clipJob.SourceVideoID),
		clipJob.SubtitleEnabled,
		func(percent int) {
			pipelinePercent := 8 + int(float64(percent)*0.62)
			p.persistProgress(ctx, clipJob, job.StatusDownloading, pipelinePercent)
		},
	)
	if err != nil {
		clipJob.Status = job.StatusFailed
		clipJob.FailureMessage = fmt.Sprintf("download failed: %v", err)
		clipJob.UpdatedAt = time.Now()
		_ = p.queue.UpdateJobStatus(ctx, clipJob)
		return clipJob, nil, err
	}

	p.persistProgress(ctx, clipJob, job.StatusClipping, 72)

	outputPath := filepath.Join(outputDir, clipJob.JobID+".mp4")
	if err := p.createClip(videoPath, subtitlePath, clipJob.StartTimeSeconds, clipJob.EndTimeSeconds, outputPath, clipJob.SubtitleEnabled, func(percent int) {
		pipelinePercent := 72 + int(float64(percent)*0.27)
		p.persistProgress(ctx, clipJob, job.StatusClipping, pipelinePercent)
	}); err != nil {
		clipJob.Status = job.StatusFailed
		clipJob.FailureMessage = fmt.Sprintf("clipping failed: %v", err)
		clipJob.UpdatedAt = time.Now()
		_ = p.queue.UpdateJobStatus(ctx, clipJob)
		return clipJob, nil, err
	}

	p.persistProgress(ctx, clipJob, job.StatusReady, 100)

	fileInfo, err := os.Stat(outputPath)
	if err != nil {
		return nil, nil, fmt.Errorf("failed to stat output: %w", err)
	}

	expiresAt := time.Now().Add(time.Duration(p.cfg.RetentionMinutes) * time.Minute)

	artifact := &job.ClipArtifact{
		ArtifactID:     fmt.Sprintf("%s-artifact", clipJob.JobID),
		JobID:          clipJob.JobID,
		FileName:       clipJob.JobID + ".mp4",
		ContentType:    "video/mp4",
		StoragePath:    outputPath,
		FileSizeBytes:  int(fileInfo.Size()),
		CreatedAt:      time.Now(),
		DownloadExpiresAt: expiresAt,
	}

	clipJob.ExpiresAt = expiresAt

	return clipJob, artifact, nil
}

func (p *Processor) persistProgress(ctx context.Context, clipJob *job.ClipJob, status job.JobStatus, percent int) {
	percent = clampProgress(percent)
	if clipJob.Status == status && clipJob.ProgressPercentage == percent {
		return
	}
	clipJob.Status = status
	clipJob.ProgressPercentage = percent
	clipJob.UpdatedAt = time.Now()
	if err := p.queue.UpdateJobStatus(ctx, clipJob); err != nil {
		log.Printf("Failed to persist %s progress for job %s: %v", status, clipJob.JobID, err)
	}
}

func (p *Processor) downloadVideo(
	ctx context.Context,
	sourceURL, destinationDir string,
	withSubtitles bool,
	onProgress func(int),
) (string, string, error) {
	if err := os.RemoveAll(destinationDir); err != nil {
		return "", "", fmt.Errorf("failed to reset source directory: %w", err)
	}
	if err := os.MkdirAll(destinationDir, 0755); err != nil {
		return "", "", fmt.Errorf("failed to create directory: %w", err)
	}

	outputTemplate := filepath.Join(destinationDir, "source.%(ext)s")
	args := []string{
		"-f", "bv+ba/b",
		"--merge-output-format", "mp4",
		"--print", "after_move:filepath",
		"--newline",
		"--progress-template", "%(progress._percent_str)s",
		"--js-runtimes", os.Getenv("YTDLP_JS_RUNTIME"),
		"--remote-components", "ejs:github",
		"-o", outputTemplate,
		"--no-playlist",
	}
	args = append(args, sourceURL)

	cmd := exec.Command("yt-dlp", args...)
	reportProgress, stopProgress := newProgressReporter(onProgress, 0, 95, 2, time.Second)
	defer stopProgress()
	stdout, err := cmd.StdoutPipe()
	if err != nil {
		return "", "", fmt.Errorf("failed to open yt-dlp stdout: %w", err)
	}
	stderr, err := cmd.StderrPipe()
	if err != nil {
		return "", "", fmt.Errorf("failed to open yt-dlp stderr: %w", err)
	}

	if err := cmd.Start(); err != nil {
		return "", "", fmt.Errorf("failed to start yt-dlp: %w", err)
	}

	output, scanErr := streamCommandOutput(ctx, stdout, stderr, func(line string) {
		if reportProgress == nil {
			return
		}
		if percent, ok := extractPercent(line); ok {
			reportProgress(percent)
		}
	})
	err = cmd.Wait()
	if scanErr != nil {
		return "", "", fmt.Errorf("failed while reading yt-dlp output: %w", scanErr)
	}
	if err != nil {
		if withSubtitles {
			log.Printf("Subtitle download failed for %s, retrying without subtitles: %s", sourceURL, strings.TrimSpace(string(output)))
			return p.downloadVideo(ctx, sourceURL, destinationDir, false, onProgress)
		}
		return "", "", fmt.Errorf("yt-dlp failed: %w, output: %s", err, string(output))
	}

	resolvedPath := resolveDownloadedPath(string(output), destinationDir)
	if resolvedPath == "" {
		return "", "", fmt.Errorf("yt-dlp completed but no output file was detected: %s", string(output))
	}

	resolvedSubtitlePath := ""
	if withSubtitles {
		resolvedSubtitlePath, err = fetchSubtitleSRT(sourceURL, destinationDir)
		if err != nil {
			return "", "", fmt.Errorf("subtitle fetch failed: %w", err)
		}
	}
	reportProgress(100)

	log.Printf("Downloaded video to %s", resolvedPath)
	return resolvedPath, resolvedSubtitlePath, nil
}

func resolveDownloadedPath(commandOutput, destinationDir string) string {
	for _, line := range strings.Split(commandOutput, "\n") {
		candidate := strings.TrimSpace(line)
		if candidate == "" {
			continue
		}
		if info, err := os.Stat(candidate); err == nil && !info.IsDir() {
			return candidate
		}
	}

	matches, err := filepath.Glob(filepath.Join(destinationDir, "source.*"))
	if err != nil {
		return ""
	}
	for _, match := range matches {
		if info, err := os.Stat(match); err == nil && !info.IsDir() {
			return match
		}
	}

	return ""
}

func resolveSubtitlePath(destinationDir string) string {
	matches, err := filepath.Glob(filepath.Join(destinationDir, "*.srt"))
	if err != nil {
		return ""
	}
	for _, match := range matches {
		if info, err := os.Stat(match); err == nil && !info.IsDir() {
			return match
		}
	}
	return ""
}

func fetchSubtitleSRT(sourceURL, destinationDir string) (string, error) {
	outputPath := filepath.Join(destinationDir, "source.srt")
	cmd := exec.Command("python3", "/app/fetch_subtitles.py", sourceURL, outputPath)
	output, err := cmd.CombinedOutput()
	if err != nil {
		return "", fmt.Errorf("python subtitle helper failed: %w, output: %s", err, strings.TrimSpace(string(output)))
	}
	resolvedPath := strings.TrimSpace(string(output))
	if resolvedPath == "" {
		resolvedPath = outputPath
	}
	if info, statErr := os.Stat(resolvedPath); statErr != nil || info.IsDir() {
		return "", fmt.Errorf("subtitle helper did not create a valid srt file: %s", resolvedPath)
	}
	return resolvedPath, nil
}

func (p *Processor) createClip(
	videoPath string,
	subtitlePath string,
	startSec, endSec int,
	outputPath string,
	subtitleEnabled bool,
	onProgress func(int),
) error {
	duration := endSec - startSec
	args := []string{"-y", "-progress", "pipe:1", "-nostats"}

	if subtitleEnabled && subtitlePath != "" {
		preparedSubtitlePath, cueCount, err := prepareSubtitleForClip(subtitlePath, startSec, endSec, filepath.Dir(outputPath))
		if err != nil {
			return fmt.Errorf("failed to prepare subtitles: %w", err)
		}
		defer func() {
			if preparedSubtitlePath != "" {
				_ = os.Remove(preparedSubtitlePath)
			}
		}()
		if preparedSubtitlePath == "" || cueCount == 0 {
			log.Printf("No subtitle cues overlap requested clip window, rendering clip without burn-in")
			subtitleEnabled = false
		} else {
			log.Printf("Prepared %d subtitle cues for clip window %d-%d", cueCount, startSec, endSec)
			subtitlePath = preparedSubtitlePath
		}
	}

	if subtitleEnabled && subtitlePath != "" {
		args = append(args,
			"-i", videoPath,
			"-ss", strconv.Itoa(startSec),
			"-t", strconv.Itoa(duration),
			"-vf", fmt.Sprintf("subtitles=%s", escapeFFmpegPath(subtitlePath)),
			"-c:v", "libx264",
			"-preset", "veryfast",
			"-crf", "23",
			"-c:a", "aac",
			"-threads", "1",
			"-movflags", "+faststart",
			outputPath,
		)
	} else {
		args = append(args,
			"-ss", strconv.Itoa(startSec),
			"-i", videoPath,
			"-t", strconv.Itoa(duration),
			"-avoid_negative_ts", "make_zero",
			"-c", "copy",
			"-movflags", "+faststart",
			outputPath,
		)
	}

	cmd := exec.Command("ffmpeg", args...)
	reportProgress, stopProgress := newProgressReporter(onProgress, 0, 98, 3, time.Second)
	defer stopProgress()
	stdout, err := cmd.StdoutPipe()
	if err != nil {
		return fmt.Errorf("failed to open ffmpeg stdout: %w", err)
	}
	stderr, err := cmd.StderrPipe()
	if err != nil {
		return fmt.Errorf("failed to open ffmpeg stderr: %w", err)
	}
	if err := cmd.Start(); err != nil {
		return fmt.Errorf("failed to start ffmpeg: %w", err)
	}

	output, scanErr := streamCommandOutput(context.Background(), stdout, stderr, func(line string) {
		if reportProgress == nil {
			return
		}
		if percent, ok := extractFFmpegPercent(line, duration); ok {
			reportProgress(percent)
		}
	})
	err = cmd.Wait()
	if scanErr != nil {
		return fmt.Errorf("failed while reading ffmpeg output: %w", scanErr)
	}
	if err != nil {
		return fmt.Errorf("ffmpeg failed: %w, output: %s", err, string(output))
	}
	reportProgress(100)

	log.Printf("Created clip at %s", outputPath)
	return nil
}

func escapeFFmpegPath(path string) string {
	escaped := strings.ReplaceAll(path, "\\", "\\\\")
	escaped = strings.ReplaceAll(escaped, ":", "\\:")
	return escaped
}

func prepareSubtitleForClip(sourcePath string, startSec, endSec int, workingDir string) (string, int, error) {
	raw, err := os.ReadFile(sourcePath)
	if err != nil {
		return "", 0, err
	}
	content := strings.ReplaceAll(string(raw), "\r\n", "\n")
	content = strings.ReplaceAll(content, "\r", "\n")
	blocks := strings.Split(content, "\n\n")

	clipStartMs := startSec * 1000
	clipEndMs := endSec * 1000
	clipDurationMs := (endSec - startSec) * 1000

	var builder strings.Builder
	cueCount := 0

	for _, block := range blocks {
		lines := strings.Split(strings.TrimSpace(block), "\n")
		if len(lines) < 2 {
			continue
		}

		timeIndex := 0
		if !strings.Contains(lines[0], "-->") {
			timeIndex = 1
		}
		if timeIndex >= len(lines) || !strings.Contains(lines[timeIndex], "-->") {
			continue
		}

		startMs, endMs, err := parseSRTWindow(lines[timeIndex])
		if err != nil {
			continue
		}
		if endMs <= clipStartMs || startMs >= clipEndMs {
			continue
		}

		shiftedStart := maxInt(0, startMs-clipStartMs)
		shiftedEnd := minInt(clipDurationMs, endMs-clipStartMs)
		if shiftedEnd <= shiftedStart {
			continue
		}

		textLines := lines[timeIndex+1:]
		if len(textLines) == 0 {
			continue
		}

		cueCount++
		builder.WriteString(strconv.Itoa(cueCount))
		builder.WriteByte('\n')
		builder.WriteString(formatSRTTime(shiftedStart))
		builder.WriteString(" --> ")
		builder.WriteString(formatSRTTime(shiftedEnd))
		builder.WriteByte('\n')
		builder.WriteString(strings.Join(textLines, "\n"))
		builder.WriteString("\n\n")
	}

	if cueCount == 0 {
		return "", 0, nil
	}

	preparedPath := filepath.Join(workingDir, "clip_subtitles.srt")
	if err := os.WriteFile(preparedPath, []byte(builder.String()), 0644); err != nil {
		return "", 0, err
	}
	return preparedPath, cueCount, nil
}

func parseSRTWindow(line string) (int, int, error) {
	parts := strings.Split(line, "-->")
	if len(parts) != 2 {
		return 0, 0, fmt.Errorf("invalid subtitle window: %s", line)
	}
	startMs, err := parseSRTTime(strings.TrimSpace(parts[0]))
	if err != nil {
		return 0, 0, err
	}
	endMs, err := parseSRTTime(strings.TrimSpace(parts[1]))
	if err != nil {
		return 0, 0, err
	}
	return startMs, endMs, nil
}

func parseSRTTime(value string) (int, error) {
	parts := strings.FieldsFunc(value, func(r rune) bool {
		return r == ':' || r == ',' || r == '.'
	})
	if len(parts) != 4 {
		return 0, fmt.Errorf("invalid subtitle time: %s", value)
	}
	hours, err := strconv.Atoi(parts[0])
	if err != nil { return 0, err }
	minutes, err := strconv.Atoi(parts[1])
	if err != nil { return 0, err }
	seconds, err := strconv.Atoi(parts[2])
	if err != nil { return 0, err }
	millis, err := strconv.Atoi(parts[3])
	if err != nil { return 0, err }
	return (((hours*60)+minutes)*60+seconds)*1000 + millis, nil
}

func formatSRTTime(totalMs int) string {
	if totalMs < 0 {
		totalMs = 0
	}
	hours := totalMs / 3600000
	minutes := (totalMs % 3600000) / 60000
	seconds := (totalMs % 60000) / 1000
	millis := totalMs % 1000
	return fmt.Sprintf("%02d:%02d:%02d,%03d", hours, minutes, seconds, millis)
}

func minInt(a, b int) int {
	if a < b {
		return a
	}
	return b
}

func maxInt(a, b int) int {
	if a > b {
		return a
	}
	return b
}

func clampProgress(percent int) int {
	if percent < 0 {
		return 0
	}
	if percent > 100 {
		return 100
	}
	return percent
}

func extractPercent(line string) (int, bool) {
	match := downloadPercentPattern.FindStringSubmatch(line)
	if len(match) < 2 {
		return 0, false
	}
	value, err := strconv.ParseFloat(match[1], 64)
	if err != nil {
		return 0, false
	}
	return clampProgress(int(value + 0.5)), true
}

func extractFFmpegPercent(line string, duration int) (int, bool) {
	if duration <= 0 || !strings.HasPrefix(line, "out_time_us=") {
		return 0, false
	}
	raw := strings.TrimPrefix(line, "out_time_us=")
	micros, err := strconv.ParseFloat(strings.TrimSpace(raw), 64)
	if err != nil {
		return 0, false
	}
	percent := int((micros / (float64(duration) * 1000000)) * 100)
	return clampProgress(percent), true
}

func streamCommandOutput(
	ctx context.Context,
	stdout io.Reader,
	stderr io.Reader,
	onLine func(string),
) ([]byte, error) {
	type result struct {
		data []byte
		err  error
	}

	readPipe := func(reader io.Reader, ch chan<- result) {
		var builder strings.Builder
		scanner := bufio.NewScanner(reader)
		buffer := make([]byte, 0, 64*1024)
		scanner.Buffer(buffer, 1024*1024)
		scanner.Split(scanCommandLines)
		for scanner.Scan() {
			line := scanner.Text()
			builder.WriteString(line)
			builder.WriteByte('\n')
			onLine(line)
		}
		ch <- result{data: []byte(builder.String()), err: scanner.Err()}
	}

	stdoutCh := make(chan result, 1)
	stderrCh := make(chan result, 1)
	go readPipe(stdout, stdoutCh)
	go readPipe(stderr, stderrCh)

	var stdoutResult, stderrResult result
	for i := 0; i < 2; i++ {
		select {
		case <-ctx.Done():
			return nil, ctx.Err()
		case stdoutResult = <-stdoutCh:
			stdoutCh = nil
		case stderrResult = <-stderrCh:
			stderrCh = nil
		}
	}

	if stdoutResult.err != nil {
		return nil, stdoutResult.err
	}
	if stderrResult.err != nil {
		return nil, stderrResult.err
	}

	combined := append(stdoutResult.data, stderrResult.data...)
	return combined, nil
}

func newProgressReporter(
	onProgress func(int),
	start int,
	max int,
	step int,
	interval time.Duration,
) (func(int), func()) {
	if onProgress == nil {
		return nil, func() {}
	}

	var current atomic.Int32
	current.Store(int32(clampProgress(start)))

	stop := make(chan struct{})
	var once sync.Once

	go func() {
		ticker := time.NewTicker(interval)
		defer ticker.Stop()
		for {
			select {
			case <-ticker.C:
				for {
					value := int(current.Load())
					if value >= max {
						break
					}
					next := value + step
					if next > max {
						next = max
					}
					if current.CompareAndSwap(int32(value), int32(next)) {
						onProgress(next)
						break
					}
				}
			case <-stop:
				return
			}
		}
	}()

	report := func(percent int) {
		percent = clampProgress(percent)
		for {
			value := int(current.Load())
			if percent <= value {
				return
			}
			if current.CompareAndSwap(int32(value), int32(percent)) {
				onProgress(percent)
				return
			}
		}
	}

	cleanup := func() {
		once.Do(func() {
			close(stop)
		})
	}

	return report, cleanup
}

func scanCommandLines(data []byte, atEOF bool) (advance int, token []byte, err error) {
	if atEOF && len(data) == 0 {
		return 0, nil, nil
	}
	for i, b := range data {
		if b == '\n' || b == '\r' {
			if i == 0 {
				return 1, nil, nil
			}
			return i + 1, data[:i], nil
		}
	}
	if atEOF {
		return len(data), data, nil
	}
	return 0, nil, nil
}
