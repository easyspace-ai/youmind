// API 类型定义
export interface Project {
  ID: string;
  Name: string;
  Description: string;
  Icon: string;
  UserID: string;
  IsArchived: boolean;
  CreatedAt: string;
  UpdatedAt: string;
  Sessions?: Session[];
  Knowledge?: KnowledgeDocument[];
}

export interface Skill {
  ID: string;
  Name: string;
  Description: string;
  Icon: string;
  Definition: string;
  IsPublic: boolean;
  UsageCount: number;
  UserID: string;
  CreatedAt: string;
  UpdatedAt: string;
}

export interface Session {
  ID: string;
  ProjectID: string;
  Title: string;
  SkillID: string;
  CreatedAt: string;
  UpdatedAt: string;
  Messages?: Message[];
}

export interface Message {
  ID: string;
  SessionID: string;
  Role: 'user' | 'assistant';
  Content: string;
  Thinking?: string;
  ThinkingTime?: number;
  CreatedAt: string;
}

export interface KnowledgeDocument {
  ID: string;
  ProjectID: string;
  Title: string;
  FilePath: string;
  ContentType: string;
  FileSize: number;
  Indexed: boolean;
  CreatedAt: string;
}

// 项目 API
export const projectAPI = {
  // 获取项目列表
  getProjects: () => api.get<Project[]>('/projects'),
  
  // 获取项目详情
  getProject: (id: string) => api.get<Project>(`/projects/${id}`),
  
  // 创建项目
  createProject: (data: { name: string; description?: string; icon?: string }) =>
    api.post<Project>('/projects', data),
  
  // 更新项目
  updateProject: (id: string, data: Partial<Project>) =>
    api.put<Project>(`/projects/${id}`, data),
  
  // 删除项目
  deleteProject: (id: string) => api.delete(`/projects/${id}`),
  
  // 归档项目
  archiveProject: (id: string) => api.post(`/projects/${id}/archive`),
};

// 技能 API
export const skillAPI = {
  // 获取技能列表
  getSkills: (params?: { is_public?: boolean }) => {
    const query = params ? `?is_public=${params.is_public}` : '';
    return api.get<Skill[]>(`/skills${query}`);
  },
  
  // 获取技能详情
  getSkill: (id: string) => api.get<Skill>(`/skills/${id}`),
  
  // 创建技能
  createSkill: (data: {
    name: string;
    description?: string;
    icon?: string;
    definition?: string;
    is_public?: boolean;
  }) => api.post<Skill>('/skills', data),
  
  // 更新技能
  updateSkill: (id: string, data: Partial<Skill>) =>
    api.put<Skill>(`/skills/${id}`, data),
  
  // 删除技能
  deleteSkill: (id: string) => api.delete(`/skills/${id}`),
  
  // 使用技能
  useSkill: (id: string) => api.post<Skill>(`/skills/${id}/use`),
};

// 会话 API
export const sessionAPI = {
  // 获取会话列表
  getSessions: (projectId: string) =>
    api.get<Session[]>(`/sessions?project_id=${projectId}`),
  
  // 获取会话详情
  getSession: (id: string) => api.get<Session>(`/sessions/${id}`),
  
  // 创建会话
  createSession: (data: {
    project_id: string;
    title?: string;
    skill_id?: string;
  }) => api.post<Session>('/sessions', data),
  
  // 删除会话
  deleteSession: (id: string) => api.delete(`/sessions/${id}`),
  
  // 获取消息历史
  getMessages: (sessionId: string) =>
    api.get<Message[]>(`/sessions/${sessionId}/messages`),
  
  // 发送消息
  createMessage: (sessionId: string, data: { role: string; content: string }) =>
    api.post<Message>(`/sessions/${sessionId}/messages`, data),
};

// 知识库 API
export const knowledgeAPI = {
  // 获取文档列表
  getDocuments: (projectId: string) =>
    api.get<KnowledgeDocument[]>(`/knowledge?project_id=${projectId}`),
  
  // 获取文档详情
  getDocument: (id: string) => api.get<KnowledgeDocument>(`/knowledge/${id}`),
  
  // 上传文档
  uploadDocument: async (
    projectId: string,
    title: string,
    file: File
  ): Promise<ApiResponse<KnowledgeDocument>> => {
    const formData = new FormData();
    formData.append('project_id', projectId);
    formData.append('title', title);
    formData.append('file', file);

    return request<KnowledgeDocument>('/knowledge', {
      method: 'POST',
      body: formData,
    });
  },
  
  // 删除文档
  deleteDocument: (id: string) => api.delete(`/knowledge/${id}`),
};

// AI API
export const aiAPI = {
  // AI 对话
  chat: (data: { messages: Message[]; model?: string; stream?: boolean }) =>
    api.post('/ai/chat', data),
  
  // 深度研究
  research: (data: { topic: string; depth?: string; sources?: string[] }) =>
    api.post('/ai/research', data),
};

import { api } from './api-config';
