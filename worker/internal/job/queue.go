package job

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"time"

	"github.com/redis/go-redis/v9"
)

type QueueManager struct {
	client *redis.Client
}

func NewQueueManager(addr string) *QueueManager {
	client := redis.NewClient(&redis.Options{
		Addr:     addr,
		Password: "",
		DB:       0,
	})
	return &QueueManager{client: client}
}

func (q *QueueManager) Close() error {
	return q.client.Close()
}

func (q *QueueManager) EnqueueJob(ctx context.Context, job *ClipJob) error {
	jobJson, err := json.Marshal(job)
	if err != nil {
		return fmt.Errorf("failed to marshal job: %w", err)
	}

	err = q.client.LPush(ctx, QueueName, jobJson).Err()
	if err != nil {
		return fmt.Errorf("failed to enqueue job: %w", err)
	}

	log.Printf("Enqueued job %s", job.JobID)
	return nil
}

func (q *QueueManager) DequeueJob(ctx context.Context) (*ClipJob, error) {
	result, err := q.client.BRPop(ctx, 5*time.Second, QueueName).Result()
	if err != nil {
		if err == redis.Nil {
			return nil, nil
		}
		return nil, fmt.Errorf("failed to dequeue job: %w", err)
	}

	if len(result) < 2 {
		return nil, nil
	}

	var job ClipJob
	if err := json.Unmarshal([]byte(result[1]), &job); err != nil {
		return nil, fmt.Errorf("failed to unmarshal job: %w", err)
	}

	job.Status = StatusValidating
	return &job, nil
}

func (q *QueueManager) UpdateJobStatus(ctx context.Context, job *ClipJob) error {
	key := fmt.Sprintf("clip-job:%s", job.JobID)
	jobJson, err := json.Marshal(job)
	if err != nil {
		return err
	}
	return q.client.Set(ctx, key, jobJson, 24*time.Hour).Err()
}

func (q *QueueManager) StoreArtifact(ctx context.Context, artifact *ClipArtifact) error {
	key := fmt.Sprintf("clip-artifact:%s", artifact.JobID)
	artifactJson, err := json.Marshal(artifact)
	if err != nil {
		return err
	}
	return q.client.Set(ctx, key, artifactJson, 24*time.Hour).Err()
}

func (q *QueueManager) GetJob(ctx context.Context, jobID string) (*ClipJob, error) {
	key := fmt.Sprintf("clip-job:%s", jobID)
	jobJson, err := q.client.Get(ctx, key).Result()
	if err == redis.Nil {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}

	var job ClipJob
	if err := json.Unmarshal([]byte(jobJson), &job); err != nil {
		return nil, err
	}
	return &job, nil
}

func (q *QueueManager) GetArtifact(ctx context.Context, jobID string) (*ClipArtifact, error) {
	key := fmt.Sprintf("clip-artifact:%s", jobID)
	artifactJson, err := q.client.Get(ctx, key).Result()
	if err == redis.Nil {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}

	var artifact ClipArtifact
	if err := json.Unmarshal([]byte(artifactJson), &artifact); err != nil {
		return nil, err
	}
	return &artifact, nil
}
