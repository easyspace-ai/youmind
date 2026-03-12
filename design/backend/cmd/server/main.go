package main

import (
	"log"
	"os"

	"github.com/gin-gonic/gin"
	"github.com/joho/godotenv"
	"youbind-backend/internal/config"
	"youbind-backend/internal/handler"
	"youbind-backend/internal/middleware"
	"youbind-backend/internal/model"
)

func main() {
	// 加载环境变量
	if err := godotenv.Load(); err != nil {
		log.Println("Warning: .env file not found, using environment variables")
	}

	// 初始化配置
	cfg := config.LoadConfig()

	// 初始化数据库
	db, err := model.InitDatabase(cfg.DatabaseURL)
	if err != nil {
		log.Fatalf("Failed to initialize database: %v", err)
	}

	// 自动迁移模型
	if err := model.AutoMigrate(db); err != nil {
		log.Fatalf("Failed to auto migrate: %v", err)
	}

	// 创建 Gin 引擎
	r := gin.Default()

	// 配置 CORS
	r.Use(middleware.CORS())

	// 健康检查
	r.GET("/health", func(c *gin.Context) {
		c.JSON(200, gin.H{
			"status": "ok",
			"version": "1.0.0",
		})
	})

	// API v1 路由
	v1 := r.Group("/api/v1")
	{
		// 项目接口
		projectHandler := handler.NewProjectHandler(db)
		projects := v1.Group("/projects")
		{
			projects.POST("", projectHandler.CreateProject)
			projects.GET("", projectHandler.GetProjects)
			projects.GET("/:id", projectHandler.GetProject)
			projects.PUT("/:id", projectHandler.UpdateProject)
			projects.DELETE("/:id", projectHandler.DeleteProject)
			projects.POST("/:id/archive", projectHandler.ArchiveProject)
		}

		// 技能接口
		skillHandler := handler.NewSkillHandler(db)
		skills := v1.Group("/skills")
		{
			skills.POST("", skillHandler.CreateSkill)
			skills.GET("", skillHandler.GetSkills)
			skills.GET("/:id", skillHandler.GetSkill)
			skills.PUT("/:id", skillHandler.UpdateSkill)
			skills.DELETE("/:id", skillHandler.DeleteSkill)
			skills.POST("/:id/use", skillHandler.UseSkill)
		}

		// 会话接口
		sessionHandler := handler.NewSessionHandler(db)
		sessions := v1.Group("/sessions")
		{
			sessions.POST("", sessionHandler.CreateSession)
			sessions.GET("", sessionHandler.GetSessions)
			sessions.GET("/:id", sessionHandler.GetSession)
			sessions.DELETE("/:id", sessionHandler.DeleteSession)
			sessions.GET("/:id/messages", sessionHandler.GetMessages)
			sessions.POST("/:id/messages", sessionHandler.CreateMessage)
		}

		// 知识库接口
		knowledgeHandler := handler.NewKnowledgeHandler(db)
		knowledge := v1.Group("/knowledge")
		{
			knowledge.POST("", knowledgeHandler.UploadDocument)
			knowledge.GET("", knowledgeHandler.GetDocuments)
			knowledge.GET("/:id", knowledgeHandler.GetDocument)
			knowledge.DELETE("/:id", knowledgeHandler.DeleteDocument)
		}

		// AI 接口
		aiHandler := handler.NewAIHandler(db)
		ai := v1.Group("/ai")
		{
			ai.POST("/chat", aiHandler.Chat)
			ai.POST("/research", aiHandler.Research)
		}
	}

	// 启动服务器
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	log.Printf("Starting server on port %s", port)
	if err := r.Run(":" + port); err != nil {
		log.Fatalf("Failed to start server: %v", err)
	}
}
