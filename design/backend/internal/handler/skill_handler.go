package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
	"youbind-backend/internal/model"
)

type SkillHandler struct {
	db *gorm.DB
}

func NewSkillHandler(db *gorm.DB) *SkillHandler {
	return &SkillHandler{db: db}
}

// CreateSkill 创建技能
func (h *SkillHandler) CreateSkill(c *gin.Context) {
	var req struct {
		Name        string `json:"name" binding:"required"`
		Description string `json:"description"`
		Icon        string `json:"icon"`
		Definition  string `json:"definition"`
		IsPublic    bool   `json:"is_public"`
	}

	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	skill := model.Skill{
		ID:          model.GenerateUUID(),
		Name:        req.Name,
		Description: req.Description,
		Icon:        req.Icon,
		Definition:  req.Definition,
		IsPublic:    req.IsPublic,
	}

	if err := h.db.Create(&skill).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to create skill"})
		return
	}

	c.JSON(http.StatusCreated, skill)
}

// GetSkills 获取技能列表
func (h *SkillHandler) GetSkills(c *gin.Context) {
	var skills []model.Skill
	
	query := h.db
	
	// 过滤公开/私有
	if isPublic := c.Query("is_public"); isPublic != "" {
		query = query.Where("is_public = ?", isPublic == "true")
	}

	if err := query.Order("usage_count DESC").Find(&skills).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to get skills"})
		return
	}

	c.JSON(http.StatusOK, skills)
}

// GetSkill 获取技能详情
func (h *SkillHandler) GetSkill(c *gin.Context) {
	id := c.Param("id")
	
	var skill model.Skill
	if err := h.db.First(&skill, "id = ?", id).Error; err != nil {
		if err == gorm.ErrRecordNotFound {
			c.JSON(http.StatusNotFound, gin.H{"error": "Skill not found"})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to get skill"})
		return
	}

	c.JSON(http.StatusOK, skill)
}

// UpdateSkill 更新技能
func (h *SkillHandler) UpdateSkill(c *gin.Context) {
	id := c.Param("id")
	
	var req struct {
		Name        string `json:"name"`
		Description string `json:"description"`
		Icon        string `json:"icon"`
		Definition  string `json:"definition"`
		IsPublic    bool   `json:"is_public"`
	}

	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	var skill model.Skill
	if err := h.db.First(&skill, "id = ?", id).Error; err != nil {
		if err == gorm.ErrRecordNotFound {
			c.JSON(http.StatusNotFound, gin.H{"error": "Skill not found"})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to update skill"})
		return
	}

	updates := make(map[string]interface{})
	if req.Name != "" {
		updates["name"] = req.Name
	}
	if req.Description != "" {
		updates["description"] = req.Description
	}
	if req.Icon != "" {
		updates["icon"] = req.Icon
	}
	if req.Definition != "" {
		updates["definition"] = req.Definition
	}
	updates["is_public"] = req.IsPublic

	if err := h.db.Model(&skill).Updates(updates).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to update skill"})
		return
	}

	c.JSON(http.StatusOK, skill)
}

// DeleteSkill 删除技能
func (h *SkillHandler) DeleteSkill(c *gin.Context) {
	id := c.Param("id")
	
	if err := h.db.Delete(&model.Skill{}, "id = ?", id).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to delete skill"})
		return
	}

	c.JSON(http.StatusOK, gin.H{"message": "Skill deleted"})
}

// UseSkill 使用技能
func (h *SkillHandler) UseSkill(c *gin.Context) {
	id := c.Param("id")
	
	var skill model.Skill
	if err := h.db.First(&skill, "id = ?", id).Error; err != nil {
		if err == gorm.ErrRecordNotFound {
			c.JSON(http.StatusNotFound, gin.H{"error": "Skill not found"})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to use skill"})
		return
	}

	// 增加使用次数
	if err := h.db.Model(&skill).Update("usage_count", skill.UsageCount+1).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to update usage count"})
		return
	}

	c.JSON(http.StatusOK, skill)
}
