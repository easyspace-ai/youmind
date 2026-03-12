import { create } from 'zustand'
import { projectApi, chatApi, skillApi } from '@/services/api'
import { 
  Project as TProject, 
  Message as TMessage,
  Session as TSession,
  Resource,
  Skill as TSkill
} from '@/types'

// 项目类型
export interface Project {
  id: string
  name: string
  description?: string
  cover_image?: string | null
  status: "active" | "archived" | "deleted"
  created_at: string
  updated_at: string
}

// 消息类型
export interface Message {
  id: string
  project_id: string
  role: 'user' | 'assistant'
  content: string
  skill_id?: string
  attachments?: any
  created_at: string
}

// 技能类型
export interface Skill {
  id: string
  name: string
  description?: string
  icon?: string
  category: string
  author?: string
  users_count: number
  rating: number
  tags?: string[]
  is_installed: boolean
  is_personal: boolean
  is_recommended: boolean
  created_at: string
  updated_at: string
}

// Store 状态
interface AppState {
  // 加载状态
  loading: boolean
  isStreaming: boolean
  error: string | null
  
  // 项目
  projects: TProject[]
  currentProject: TProject | null
  sessions: TSession[]
  resources: Resource[]
  messages: TMessage[]

  // 技能
  skills: TSkill[]
  installedSkills: TSkill[]
  recommendedSkills: TSkill[]
  
  // Actions
  // 项目
  fetchProjects: (status?: string) => Promise<void>
  fetchProject: (id: string) => Promise<void>
  createProject: (data: { name: string; description?: string }) => Promise<TProject>
  updateProject: (id: string, data: Partial<TProject>) => Promise<void>
  deleteProject: (id: string) => Promise<void>
  setCurrentProject: (project: TProject | null) => void
  
  // 消息
  uploadResource: (projectId: string, file: File) => Promise<any>
  fetchResources: (projectId: string, type?: string) => Promise<void>
  createResource: (projectId: string, data: { type: string; name: string; content?: string; url?: string }) => Promise<any>
  deleteResource: (projectId: string, resourceId: string) => Promise<void>
  updateMessage: (projectId: string, messageId: string, content: string) => Promise<void>
  deleteMessage: (projectId: string, messageId: string) => Promise<void>
  updateResource: (projectId: string, resourceId: string, data: { name?: string; content?: string }) => Promise<void>
  fetchMessages: (projectId: string) => Promise<void>
  fetchSessions: (projectId: string) => Promise<void>
  fetchMessagesBySession: (projectId: string, sessionId: string) => Promise<void>
  createSession: (projectId: string, title?: string) => Promise<TSession>
  updateSession: (projectId: string, sessionId: string, title: string) => Promise<void>
  deleteSession: (projectId: string, sessionId: string) => Promise<void>
  sendMessage: (projectId: string, content: string, skillId?: string) => Promise<void>
  sendMessageStream: (projectId: string, sessionId: string | undefined, content: string, skillId?: string, onChunk?: (text: string) => void, model?: string, mode?: string) => Promise<void>
  sendW6PageFromOutlineStream: (projectId: string, payload: { title: string; outline: string; knowledgePoints?: string }, callbacks?: { onResult?: (resource: any) => void; onError?: (err: string) => void }) => Promise<void>
  
  // 技能
  fetchSkills: (params?: { category?: string; installed?: boolean; search?: string }) => Promise<void>
  fetchInstalledSkills: () => Promise<void>
  fetchRecommendedSkills: (limit?: number) => Promise<void>
  installSkill: (id: string) => Promise<void>
  uninstallSkill: (id: string) => Promise<void>
  
  // 工具
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
}

export const useAppStore = create<AppState>((set, get) => ({
  // 初始状态
  loading: false,
  isStreaming: false,
  error: null,
  projects: [],
  currentProject: null,
  sessions: [] as TSession[],
  resources: [] as Resource[],
  messages: [],
  skills: [],
  installedSkills: [],
  recommendedSkills: [],
  
  // 项目操作
  fetchProjects: async (status?: string) => {
    try {
      set({ loading: true, error: null })
      const projects = await projectApi.list({ status, limit: 50 })
      set({ projects, loading: false })
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },
  
  fetchProject: async (id: string) => {
    try {
      set({ loading: true, error: null })
      const project = await projectApi.get(id)
      set({ currentProject: project, loading: false })
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },
  
  createProject: async (data: { name: string; description?: string }) => {
    try {
      set({ loading: true, error: null })
      const project = await projectApi.create(data)
      set(state => ({ 
        projects: [project, ...state.projects],
        loading: false 
      }))
      return project
    } catch (error: any) {
      set({ error: error.message, loading: false })
      throw error
    }
  },
  
  updateProject: async (id: string, data: Partial<Project>) => {
    try {
      set({ loading: true, error: null })
      const updated = await projectApi.update(id, data)
      set(state => ({
        projects: state.projects.map(p => p.id === id ? updated : p),
        currentProject: state.currentProject?.id === id ? updated : state.currentProject,
        loading: false
      }))
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },
  
  deleteProject: async (id: string) => {
    try {
      set({ loading: true, error: null })
      await projectApi.delete(id)
      set(state => ({
        projects: state.projects.filter(p => p.id !== id),
        currentProject: state.currentProject?.id === id ? null : state.currentProject,
        loading: false
      }))
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },
  
  setCurrentProject: (project: Project | null) => {
    set({ currentProject: project, messages: [] })
  },
  
  // 消息操作
  
  fetchResources: async (projectId: string, type?: string) => {
    try {
      set({ loading: true, error: null })
      const resources = await projectApi.getResources(projectId, type)
      set({ resources, loading: false })
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },
  createResource: async (projectId: string, data: { type: string; name: string; content?: string; url?: string }) => {
    try {
      set({ loading: true, error: null })
      const resource = await projectApi.createResource(projectId, data)
      set(state => ({ resources: [resource, ...state.resources], loading: false }))
      return resource
    } catch (error: any) {
      set({ error: error.message, loading: false })
      throw error
    }
  },
  updateMessage: async (projectId, messageId, content) => {
    try {
      await projectApi.updateMessage(projectId, messageId, content)
      set(state => ({
        messages: state.messages.map(m => m.id === messageId ? { ...m, content } : m)
      }))
    } catch (error: any) {
      set({ error: error.message })
    }
  },
  
  deleteMessage: async (projectId, messageId) => {
    try {
      await projectApi.deleteMessage(projectId, messageId)
      set(state => ({
        messages: state.messages.filter(m => m.id !== messageId)
      }))
    } catch (error: any) {
      set({ error: error.message })
    }
  },

  updateResource: async (projectId, resourceId, data) => {
    try {
      const updated = await projectApi.updateResource(projectId, resourceId, data)
      set(state => ({
        resources: state.resources.map(r => r.id === resourceId ? { ...r, ...data } : r)
      }))
    } catch (error: any) {
      set({ error: error.message })
    }
  },

  deleteResource: async (projectId: string, resourceId: string) => {
    try {
      set({ loading: true, error: null })
      await projectApi.deleteResource(projectId, resourceId)
      set(state => ({ 
        resources: state.resources.filter((r: any) => r.id !== resourceId),
        loading: false 
      }))
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },

  uploadResource: async (projectId: string, file: File) => {
    try {
      set({ loading: true, error: null })
      const resource = await projectApi.uploadResource(projectId, file)
      set({ loading: false })
      return resource
    } catch (error: any) {
      set({ error: error.message, loading: false })
      throw error
    }
  },
  fetchMessages: async (projectId: string) => {
    try {
      set({ loading: true, error: null })
      const messages = await projectApi.getMessages(projectId)
      set({ messages, loading: false })
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },

  fetchSessions: async (projectId: string) => {
    try {
      set({ error: null })
      const sessions = await projectApi.listSessions(projectId)
      set({ sessions })
    } catch (error: any) {
      set({ error: error.message, sessions: [] })
    }
  },

  fetchMessagesBySession: async (projectId: string, sessionId: string) => {
    try {
      set({ loading: true, error: null })
      const messages = await projectApi.getSessionMessages(projectId, sessionId)
      set({ messages, loading: false })
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },

  createSession: async (projectId: string, title?: string) => {
    const session = await projectApi.createSession(projectId, title ? { title } : undefined)
    set(state => ({ sessions: [session, ...state.sessions] }))
    return session
  },

  updateSession: async (projectId: string, sessionId: string, title: string) => {
    await projectApi.updateSession(projectId, sessionId, { title })
    set(state => ({
      sessions: state.sessions.map(s => s.id === sessionId ? { ...s, title } : s)
    }))
  },

  deleteSession: async (projectId: string, sessionId: string) => {
    await projectApi.deleteSession(projectId, sessionId)
    set(state => ({ sessions: state.sessions.filter(s => s.id !== sessionId) }))
  },

  sendMessage: async (projectId: string, content: string, skillId?: string) => {
    try {
      set({ loading: true, error: null })
      
      // 添加用户消息
      const userMsg = {
        id: 'temp-' + Date.now(),
        project_id: projectId,
        role: 'user' as const,
        content,
        skill_id: skillId,
        created_at: new Date().toISOString()
      }
      set(state => ({ messages: [...state.messages, userMsg] }))
      
      // 获取 AI 回复
      const response = await chatApi.send({
        message: content,
        projectId,
        skillId
      })
      
      // 添加 AI 消息
      set(state => ({ 
        messages: [...state.messages, response],
        loading: false 
      }))
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },
  
  sendMessageStream: async (projectId: string, sessionId: string | undefined, content: string, skillId?: string, onChunk?: (text: string) => void, model?: string, mode?: string) => {
    set({ isStreaming: true })
    const userMsg = {
      id: 'temp-' + Date.now(),
      project_id: projectId,
      session_id: sessionId,
      role: 'user' as const,
      content,
      skill_id: skillId,
      created_at: new Date().toISOString()
    }
    set(state => ({ messages: [...state.messages, userMsg] }))

    const aiMsgId = 'ai-' + Date.now()
    const aiMsg = {
      id: aiMsgId,
      project_id: projectId,
      session_id: sessionId,
      role: 'assistant' as const,
      content: '',
      created_at: new Date().toISOString()
    }
    set(state => ({ messages: [...state.messages, aiMsg] }))

    let fullContent = ''
    try {
      let isFirstChunk = true
      for await (const chunkEvent of chatApi.stream({ message: content, projectId, sessionId, skillId, model, mode }) as any) {
        if (isFirstChunk) {
          set({ isStreaming: false })
          isFirstChunk = false
        }
        
        if (chunkEvent.type === 'status') {
          set(state => ({
            messages: state.messages.map(m => 
              m.id === aiMsgId ? { ...m, status: chunkEvent.value } : m
            )
          }))
          continue
        } else if (chunkEvent.type === 'status_clear') {
          set(state => ({
            messages: state.messages.map(m => 
              m.id === aiMsgId ? { ...m, status: undefined } : m
            )
          }))
          continue
        }

        const chunkText = chunkEvent.value || ''
        fullContent += chunkText
        
        set(state => ({
          messages: state.messages.map(m => 
            m.id === aiMsgId ? { ...m, content: fullContent } : m
          )
        }))
        
        onChunk?.(chunkText)
      }
      if (isFirstChunk) {
        set({ isStreaming: false })
      }
      // 流式结束后刷新会话列表，使后端自动生成的会话标题出现在侧栏
      get().fetchSessions(projectId)
    } catch (error: any) {
      // 如果后端还没实现 /chat/stream（HTTP 501），自动退回非流式接口，至少保证有完整回复
      if (String(error?.message || '').includes('501')) {
        try {
          const resp = await chatApi.send({ message: content, projectId, sessionId, skillId, model, mode })
          fullContent = resp.content || ''
          set(state => ({
            isStreaming: false,
            messages: state.messages.map(m =>
              m.id === aiMsgId ? { ...m, content: fullContent } : m
            ),
          }))
        } catch (e: any) {
          set({ isStreaming: false, error: e?.message || '发送失败' })
        }
      } else {
        set({ isStreaming: false, error: error.message })
      }
    }

    // 流式或回退模式结束后，如果有项目 ID 和非空内容，则保存到右侧输出资源
    if (projectId && fullContent.trim()) {
      try {
        const title = fullContent.split('\n').find(l => l.trim())?.slice(0, 40) || 'AI 输出'
        await get().createResource(projectId, {
          type: 'output',
          name: title,
          content: fullContent,
        })
        await get().fetchResources(projectId)
      } catch (e) {
        // 这里静默失败即可，避免打断聊天体验
        console.error('保存输出资源失败', e)
      }
    }
  },

  sendW6PageFromOutlineStream: async (projectId, payload, callbacks = {}) => {
    const { onResult, onError } = callbacks
    const userMsg = {
      id: 'temp-' + Date.now(),
      project_id: projectId,
      role: 'user' as const,
      content: payload.outline || payload.title,
      created_at: new Date().toISOString(),
    }
    set(state => ({ messages: [...state.messages, userMsg] }))
    const aiMsgId = 'w6-' + Date.now()
    const aiMsg = {
      id: aiMsgId,
      project_id: projectId,
      role: 'assistant' as const,
      content: '',
      created_at: new Date().toISOString(),
    }
    set(state => ({ messages: [...state.messages, aiMsg] }))
    const steps: string[] = []
    await projectApi.generatePageFromOutlineStream(
      projectId,
      { title: payload.title, outline: payload.outline, knowledgePoints: payload.knowledgePoints },
      {
        onProgress: (_step, message) => {
          steps.push(message)
          set(state => ({
            messages: state.messages.map(m =>
              m.id === aiMsgId ? { ...m, content: '正在生成动态讲义…\n\n' + steps.join('\n') } : m
            ),
          }))
        },
        onResult: (resource) => {
          set(state => ({
            messages: state.messages.map(m =>
              m.id === aiMsgId ? { ...m, content: '动态讲义已生成，请查看右侧「输出内容」。' } : m
            ),
          }))
          get().fetchResources(projectId)
          onResult?.(resource)
        },
        onError: (detail) => {
          set(state => ({
            messages: state.messages.map(m =>
              m.id === aiMsgId ? { ...m, content: '生成失败：' + detail } : m
            ),
          }))
          onError?.(detail)
        },
      }
    )
  },

  // 技能操作
  fetchSkills: async (params?: { category?: string; installed?: boolean; search?: string }) => {
    try {
      set({ loading: true, error: null })
      const skills = await skillApi.list(params)
      set({ skills, loading: false })
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },
  
  fetchInstalledSkills: async () => {
    try {
      const installedSkills = await skillApi.getInstalled()
      set({ installedSkills })
    } catch (error: any) {
      console.error('Failed to fetch installed skills:', error)
    }
  },
  
  fetchRecommendedSkills: async (limit = 4) => {
    try {
      const recommendedSkills = await skillApi.getRecommended(limit)
      set({ recommendedSkills })
    } catch (error: any) {
      console.error('Failed to fetch recommended skills:', error)
    }
  },
  
  installSkill: async (id: string) => {
    try {
      await skillApi.install(id)
      
      // 更新技能状态
      set(state => ({
        skills: state.skills.map(s => 
          s.id === id ? { ...s, is_installed: true, users_count: s.users_count + 1 } : s
        ),
        installedSkills: [...state.installedSkills, state.skills.find(s => s.id === id)].filter(Boolean) as Skill[],
        recommendedSkills: state.recommendedSkills.map(s =>
          s.id === id ? { ...s, is_installed: true, users_count: s.users_count + 1 } : s
        )
      }))
    } catch (error: any) {
      set({ error: error.message })
    }
  },
  
  uninstallSkill: async (id: string) => {
    try {
      await skillApi.uninstall(id)
      
      // 更新技能状态
      set(state => ({
        skills: state.skills.map(s => 
          s.id === id ? { ...s, is_installed: false } : s
        ),
        installedSkills: state.installedSkills.filter(s => s.id !== id),
        recommendedSkills: state.recommendedSkills.map(s =>
          s.id === id ? { ...s, is_installed: false } : s
        )
      }))
    } catch (error: any) {
      set({ error: error.message })
    }
  },
  
  // 工具方法
  setLoading: (loading: boolean) => set({ loading }),
  setError: (error: string | null) => set({ error }),
}))