package model

import (
	"time"

	"github.com/google/uuid"
	"gorm.io/driver/sqlite"
	"gorm.io/gorm"
)

// Project 项目模型
type Project struct {
	ID          string    `gorm:"primaryKey;type:uuid"`
	Name        string    `gorm:"not null"`
	Description string    `gorm:"type:text"`
	Icon        string    `gorm:"size:50"`
	UserID      string    `gorm:"type:uuid"`
	IsArchived  bool      `gorm:"default:false"`
	CreatedAt   time.Time `gorm:"autoCreateTime"`
	UpdatedAt   time.Time `gorm:"autoUpdateTime"`
	
	Sessions   []Session  `gorm:"foreignKey:ProjectID"`
	Knowledge  []KnowledgeDocument `gorm:"foreignKey:ProjectID"`
}

// Skill 技能模型
type Skill struct {
	ID          string    `gorm:"primaryKey;type:uuid"`
	Name        string    `gorm:"not null"`
	Description string    `gorm:"type:text"`
	Icon        string    `gorm:"size:50"`
	Definition  string    `gorm:"type:jsonb"` // JSON 字符串存储技能定义
	IsPublic    bool      `gorm:"default:false"`
	UsageCount  int       `gorm:"default:0"`
	UserID      string    `gorm:"type:uuid"`
	CreatedAt   time.Time `gorm:"autoCreateTime"`
	UpdatedAt   time.Time `gorm:"autoUpdateTime"`
}

// Session 会话模型
type Session struct {
	ID        string    `gorm:"primaryKey;type:uuid"`
	ProjectID string    `gorm:"type:uuid;not null"`
	Title     string
	SkillID   string    `gorm:"type:uuid"`
	CreatedAt time.Time `gorm:"autoCreateTime"`
	UpdatedAt time.Time `gorm:"autoUpdateTime"`
	
	Project  Project   `gorm:"foreignKey:ProjectID"`
	Messages []Message `gorm:"foreignKey:SessionID"`
}

// Message 消息模型
type Message struct {
	ID           string    `gorm:"primaryKey;type:uuid"`
	SessionID    string    `gorm:"type:uuid;not null"`
	Role         string    `gorm:"not null;size:20"` // 'user' | 'assistant'
	Content      string    `gorm:"type:text;not null"`
	Thinking     string    `gorm:"type:text"`
	ThinkingTime int       `gorm:"default:0"`
	CreatedAt    time.Time `gorm:"autoCreateTime"`
	
	Session Session `gorm:"foreignKey:SessionID"`
}

// KnowledgeDocument 知识文档模型
type KnowledgeDocument struct {
	ID          string    `gorm:"primaryKey;type:uuid"`
	ProjectID   string    `gorm:"type:uuid;not null"`
	Title       string    `gorm:"not null"`
	FilePath    string
	ContentType string    `gorm:"size:50"`
	FileSize    int64
	Indexed     bool      `gorm:"default:false"`
	CreatedAt   time.Time `gorm:"autoCreateTime"`
	
	Project Project `gorm:"foreignKey:ProjectID"`
}

// 初始化数据库
func InitDatabase(dbPath string) (*gorm.DB, error) {
	db, err := gorm.Open(sqlite.Open(dbPath), &gorm.Config{})
	if err != nil {
		return nil, err
	}
	return db, nil
}

// 自动迁移模型
func AutoMigrate(db *gorm.DB) error {
	return db.AutoMigrate(
		&Project{},
		&Skill{},
		&Session{},
		&Message{},
		&KnowledgeDocument{},
	)
}

// 生成 UUID
func GenerateUUID() string {
	return uuid.New().String()
}
