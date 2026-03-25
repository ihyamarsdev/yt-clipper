package config

import (
	"fmt"
	"os"
	"strconv"
	"time"
)

type Config struct {
	StorageRoot      string
	OutputRoot       string
	RetentionMinutes int
	PollInterval     time.Duration
	DragonflyAddr    string
	Concurrency     int
}

func Load() *Config {
	return &Config{
		StorageRoot:      getEnv("CLIP_STORAGE_ROOT", "/app/data"),
		OutputRoot:       getEnv("CLIP_OUTPUT_ROOT", "/app/data/output"),
		RetentionMinutes: getEnvInt("CLIP_RETENTION_MINUTES", 30),
		PollInterval:     getEnvDuration("WORKER_POLL_INTERVAL_SECONDS", 5*time.Second),
		DragonflyAddr:    getEnv("DRAGONFLY_ADDR", "localhost:6379"),
		Concurrency:      getEnvInt("WORKER_CONCURRENCY", 2),
	}
}

func getEnv(key, defaultValue string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return defaultValue
}

func getEnvInt(key string, defaultValue int) int {
	if value := os.Getenv(key); value != "" {
		var intValue int
		if _, err := fmt.Sscanf(value, "%d", &intValue); err == nil {
			return intValue
		}
	}
	return defaultValue
}

func getEnvDuration(key string, defaultValue time.Duration) time.Duration {
	if value := os.Getenv(key); value != "" {
		if seconds, err := strconv.Atoi(value); err == nil {
			return time.Duration(seconds) * time.Second
		}
	}
	return defaultValue
}

func (c *Config) StoragePaths() (string, string) {
	return c.StorageRoot, c.OutputRoot
}

func (c *Config) EnsureDirectories() error {
	paths := []string{c.StorageRoot, c.OutputRoot}
	for _, p := range paths {
		if err := os.MkdirAll(p, 0755); err != nil {
			return err
		}
	}
	return nil
}
