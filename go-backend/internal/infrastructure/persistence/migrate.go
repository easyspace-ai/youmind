package persistence

import (
	"database/sql"
	"embed"
	"log"
	"sort"
	"strings"
)

const schemaMigrationsTable = `CREATE TABLE IF NOT EXISTS schema_migrations (
	version VARCHAR(255) PRIMARY KEY,
	applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);`

//go:embed migrations/*.sql
var migrationsFS embed.FS

// RunMigrations 在启动时执行未应用的迁移（仅执行 .up.sql），按版本号顺序
func RunMigrations(db *sql.DB) error {
	if _, err := db.Exec(schemaMigrationsTable); err != nil {
		return err
	}
	entries, err := migrationsFS.ReadDir("migrations")
	if err != nil {
		return err
	}
	var upFiles []string
	for _, e := range entries {
		name := e.Name()
		if strings.HasSuffix(name, ".up.sql") {
			upFiles = append(upFiles, name)
		}
	}
	sort.Strings(upFiles)
	for _, name := range upFiles {
		version := strings.TrimSuffix(name, ".up.sql")
		var applied string
		err := db.QueryRow("SELECT version FROM schema_migrations WHERE version = $1", version).Scan(&applied)
		if err == nil {
			continue
		}
		if err != sql.ErrNoRows {
			return err
		}
		body, err := migrationsFS.ReadFile("migrations/" + name)
		if err != nil {
			return err
		}
		tx, err := db.Begin()
		if err != nil {
			return err
		}
		if _, err := tx.Exec(string(body)); err != nil {
			_ = tx.Rollback()
			return err
		}
		if _, err := tx.Exec("INSERT INTO schema_migrations (version) VALUES ($1)", version); err != nil {
			_ = tx.Rollback()
			return err
		}
		if err := tx.Commit(); err != nil {
			return err
		}
		log.Printf("✅ migration applied: %s", version)
	}
	return nil
}
