package job

import "time"

type JobStatus string

const (
	StatusQueued     JobStatus = "queued"
	StatusValidating JobStatus = "validating"
	StatusDownloading JobStatus = "downloading"
	StatusClipping  JobStatus = "clipping"
	StatusReady     JobStatus = "ready"
	StatusFailed    JobStatus = "failed"
	StatusExpired   JobStatus = "expired"
)

type ClipJob struct {
	JobID              string    `json:"jobId"`
	SourceURL          string    `json:"sourceUrl"`
	SourceType         string    `json:"sourceType"`
	StartTimeSeconds   int       `json:"startTimeSeconds"`
	EndTimeSeconds     int       `json:"endTimeSeconds"`
	DurationSeconds    int       `json:"durationSeconds"`
	Status             JobStatus `json:"status"`
	ProgressPercentage int       `json:"progressPercentage"`
	SourceVideoID      string    `json:"sourceVideoId,omitempty"`
	SourceCacheStatus  string    `json:"sourceCacheStatus,omitempty"`
	FailureCode        string    `json:"failureCode,omitempty"`
	FailureMessage     string    `json:"failureMessage,omitempty"`
	Retryable          bool      `json:"retryable,omitempty"`
	SubtitleEnabled    bool      `json:"subtitleEnabled"`
	SubmittedAt        time.Time `json:"submittedAt"`
	UpdatedAt         time.Time `json:"updatedAt"`
	ExpiresAt          time.Time `json:"expiresAt,omitempty"`
}

type ClipArtifact struct {
	ArtifactID     string    `json:"artifactId"`
	JobID          string    `json:"jobId"`
	FileName       string    `json:"fileName"`
	ContentType    string    `json:"contentType"`
	StoragePath    string    `json:"storagePath"`
	FileSizeBytes  int       `json:"fileSizeBytes"`
	CreatedAt      time.Time `json:"createdAt"`
	DownloadExpiresAt time.Time `json:"downloadExpiresAt,omitempty"`
}

const (
	QueueName = "clip-jobs:queued"
	ProcessingSet = "clip-jobs:processing"
)
