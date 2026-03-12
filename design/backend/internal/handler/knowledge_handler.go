package handler

import (
	"net/http"
	"os"
	"path/filepath"

	"github.com/gin-gonic/gin"
	"github.com/google/uuid"
	"gorm.io/gorm"
	"youbind-backend/internal/model"
)

type KnowledgeHandler struct {
	db *gorm.DB
}

func NewKnowledgeHandler(db *gorm.DB) *KnowledgeHandler {
	return &KnowledgeHandler{db: db}
}

// UploadDocument 上传文档
func (h *KnowledgeHandler) UploadDocument(c *gin.Context) {
	projectID := c.PostForm("project_id")
	title := c.PostForm("title")
	
	if projectID == "" || title == "" {
		c.JSON(http.StatusBadRequest, gin.H{"error": "project_id and title are required"})
		return
	}

	// 获取上传的文件
	file, err := c.FormFile("file")
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "File is required"})
		return
	}

	// 创建上传目录
	uploadDir := "./uploads"
	if err := os.MkdirAll(uploadDir, 0755); err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to create upload directory"})
		return
	}

	// 生成唯一文件名
	fileExt := filepath.Ext(file.Filename)
	fileName := uuid.New().String() + fileExt
	filePath := filepath.Join(uploadDir, fileName)

	// 保存文件
	if err := c.SaveUploadedFile(file, filePath); err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to save file"})
		return
	}

	// 创建文档记录
	doc := model.KnowledgeDocument{
		ID:          model.GenerateUUID(),
		ProjectID:   projectID,
		Title:       title,
		FilePath:    filePath,
		ContentType: file.Header.Get("Content-Type"),
		FileSize:    file.Size,
		Indexed:     false,
	}

	if err := h.db.Create(&doc).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to create document record"})
		return
	}

	c.JSON(http.StatusCreated, doc)
}

// GetDocuments 获取文档列表
func (h *KnowledgeHandler) GetDocuments(c *gin.Context) {
	var documents []model.KnowledgeDocument
	
	projectID := c.Query("project_id")
	if projectID == "" {
		c.JSON(http.StatusBadRequest, gin.H{"error": "project_id is required"})
		return
	}

	if err := h.db.Where("project_id = ?", projectID).Order("created_at DESC").Find(&documents).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to get documents"})
		return
	}

	c.JSON(http.StatusOK, documents)
}

// GetDocument 获取文档详情
func (h *KnowledgeHandler) GetDocument(c *gin.Context) {
	id := c.Param("id")
	
	var doc model.KnowledgeDocument
	if err := h.db.First(&doc, "id = ?", id).Error; err != nil {
		if err == gorm.ErrRecordNotFound {
			c.JSON(http.StatusNotFound, gin.H{"error": "Document not found"})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to get document"})
		return
	}

	c.JSON(http.StatusOK, doc)
}

// DeleteDocument 删除文档
func (h *KnowledgeHandler) DeleteDocument(c *gin.Context) {
	id := c.Param("id")
	
	// 先获取文档信息以删除文件
	var doc model.KnowledgeDocument
	if err := h.db.First(&doc, "id = ?", id).Error; err != nil {
		if err == gorm.ErrRecordNotFound {
			c.JSON(http.StatusNotFound, gin.H{"error": "Document not found"})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to delete document"})
		return
	}

	// 删除文件
	if err := os.Remove(doc.FilePath); err != nil {
		// 文件删除失败不影响数据库删除，记录日志即可
	}

	// 删除数据库记录
	if err := h.db.Delete(&model.KnowledgeDocument{}, "id = ?", id).Error; err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to delete document"})
		return
	}

	c.JSON(http.StatusOK, gin.H{"message": "Document deleted"})
}
