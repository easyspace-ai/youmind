package persistence

import (
	"database/sql/driver"
	"encoding/json"
	"errors"
	"time"

	"gorm.io/datatypes"
)

// UserModel GORM 用户表模型
type UserModel struct {
	ID               string    `gorm:"type:varchar(36);primaryKey"`
	Username         string    `gorm:"type:varchar(50);uniqueIndex;not null"`
	Email            string    `gorm:"type:varchar(100);uniqueIndex;not null"`
	HashedPassword   string    `gorm:"type:varchar(255);not null"`
	SubscriptionPlan string    `gorm:"type:varchar(20);not null;default:free"`
	CreditsBalance   int       `gorm:"not null;default:1000"`
	CreditsUsed      int       `gorm:"not null;default:0"`
	CreatedAt        time.Time `gorm:"not null"`
}

func (UserModel) TableName() string { return "users" }

// ProjectModel GORM 项目表模型
type ProjectModel struct {
	ID          string     `gorm:"type:varchar(36);primaryKey"`
	UserID      string     `gorm:"type:varchar(36);index;not null"`
	Name        string     `gorm:"type:varchar(255);not null"`
	Description *string    `gorm:"type:text"`
	CoverImage  *string    `gorm:"type:varchar(500)"`
	Status      string     `gorm:"type:varchar(20);not null;default:active"`
	CreatedAt   time.Time  `gorm:"not null"`
	UpdatedAt   time.Time  `gorm:"not null"`
}

func (ProjectModel) TableName() string { return "projects" }

// SessionModel GORM 会话表模型
type SessionModel struct {
	ID        string    `gorm:"type:varchar(36);primaryKey"`
	ProjectID string    `gorm:"type:varchar(36);index;not null"`
	Title     string    `gorm:"type:varchar(255);not null"`
	CreatedAt time.Time `gorm:"not null"`
	UpdatedAt time.Time `gorm:"not null"`
}

func (SessionModel) TableName() string { return "sessions" }

// MessageModel GORM 消息表模型
type MessageModel struct {
	ID         string         `gorm:"type:varchar(36);primaryKey"`
	ProjectID  string         `gorm:"type:varchar(36);index;not null"`
	SessionID  string         `gorm:"type:varchar(36);index;not null"`
	Role       string         `gorm:"type:varchar(20);not null"`
	Content    string         `gorm:"type:text;not null"`
	SkillID    *string        `gorm:"type:varchar(36)"`
	Attachments datatypes.JSON `gorm:"type:jsonb"`
	CreatedAt  time.Time      `gorm:"not null"`
}

func (MessageModel) TableName() string { return "messages" }

// ResourceModel GORM 资源表模型
type ResourceModel struct {
	ID        string     `gorm:"type:varchar(36);primaryKey"`
	ProjectID string     `gorm:"type:varchar(36);index;not null"`
	Type      string     `gorm:"type:varchar(20);not null"`
	Name      string     `gorm:"type:varchar(255);not null"`
	Content   *string    `gorm:"type:text"`
	URL       *string    `gorm:"type:varchar(500)"`
	Size      *string    `gorm:"type:varchar(50)"`
	CreatedAt time.Time  `gorm:"not null"`
}

func (ResourceModel) TableName() string { return "resources" }

// SkillModel GORM 技能表模型
type SkillModel struct {
	ID            string    `gorm:"type:varchar(36);primaryKey"`
	Name          string    `gorm:"type:varchar(255);not null"`
	Description   *string   `gorm:"type:text"`
	Icon          *string   `gorm:"type:varchar(50)"`
	Category      string    `gorm:"type:varchar(50);not null;default:other"`
	Author        *string   `gorm:"type:varchar(100)"`
	UsersCount    int       `gorm:"not null;default:0"`
	Rating        float64   `gorm:"not null;default:0"`
	Tags          JSONSlice `gorm:"type:jsonb"`
	SystemPrompt  *string   `gorm:"type:text"`
	IsInstalled   bool      `gorm:"not null;default:false"`
	IsPersonal    bool      `gorm:"not null;default:false"`
	IsRecommended bool      `gorm:"not null;default:false"`
	CreatedAt     time.Time `gorm:"not null"`
	UpdatedAt     time.Time `gorm:"not null"`
}

func (SkillModel) TableName() string { return "skills" }

// JSONSlice 用于 GORM 读写 []string 到 jsonb
type JSONSlice []string

func (s JSONSlice) Value() (driver.Value, error) {
	if s == nil {
		return nil, nil
	}
	return json.Marshal(s)
}

func (s *JSONSlice) Scan(value interface{}) error {
	if value == nil {
		*s = nil
		return nil
	}
	bytes, ok := value.([]byte)
	if !ok {
		return errors.New("invalid type for JSONSlice")
	}
	return json.Unmarshal(bytes, s)
}
