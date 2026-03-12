package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

type AIHandler struct {
	db *gorm.DB
}

func NewAIHandler(db *gorm.DB) *AIHandler {
	return &AIHandler{db: db}
}

// Chat AI 对话
func (h *AIHandler) Chat(c *gin.Context) {
	var req struct {
		Messages []Message `json:"messages"`
		Model    string    `json:"model"`
		Stream   bool      `json:"stream"`
	}

	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	// 模拟 AI 响应（实际应调用 OpenRouter 或其他 AI API）
	response := Message{
		Role:    "assistant",
		Content: "这是一个模拟的 AI 响应。在实际部署中，这里会调用真实的 AI API。",
	}

	c.JSON(http.StatusOK, response)
}

// Research 深度研究
func (h *AIHandler) Research(c *gin.Context) {
	var req struct {
		Topic   string `json:"topic" binding:"required"`
		Depth   string `json:"depth"`
		Sources []string `json:"sources"`
	}

	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	// 模拟深度研究响应
	response := gin.H{
		"topic": req.Topic,
		"summary": "这是一个模拟的深度研究报告。",
		"sections": []string{
			"背景介绍",
			"现状分析",
			"发展趋势",
			"结论建议",
		},
	}

	c.JSON(http.StatusOK, response)
}

type Message struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}
