import { MarkdownRenderer } from '@/components/MarkdownRenderer'
import { useState, useEffect, useRef } from 'react'
import { useParams, useLocation, useNavigate, Link } from 'react-router-dom'
import { 
  Home, FileText, Link as LinkIcon, StickyNote,
  Upload, Plus, MoreVertical, FolderOpen, MessageCircle, Pencil, Trash2, 
  FileOutput, ArrowLeft, Clock, PanelLeft, PanelLeftClose, ChevronRight, ChevronLeft, X, Archive
} from 'lucide-react'
import { cn } from '@/utils'
import { useToast } from '@/components/ui/Feedback'

import AIChatBox, { LibraryPickerModal, type ChatMessage, type Skill, type Attachment } from '@/components/AIChatBox'
import { useAppStore } from '@/stores/apiStore'
import { useSidebarStore } from '@/components/layout/Sidebar'
import { projectApi } from '@/services/api'

type ResourceType = 'documents' | 'links' | 'notes'
type MainTabType = 'resources' | 'chat'

// 三点菜单组件
function MoreMenu({ onRename, onDelete }: { onRename: () => void; onDelete: () => void }) {
  const [isOpen, setIsOpen] = useState(false)
  
  return (
    <div className="relative group">
      <button 
        onClick={(e) => { e.stopPropagation(); setIsOpen(!isOpen) }}
        className="p-1.5 text-gray-400 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-all opacity-0 group-hover:opacity-100"
      >
        <MoreVertical size={14} />
      </button>
      {isOpen && (
        <>
          <div className="fixed inset-0 z-10" onClick={() => setIsOpen(false)} />
          <div className="absolute right-0 top-full mt-1 bg-white rounded-xl border border-gray-100 shadow-xl shadow-gray-900/10 z-20 min-w-[140px] py-1 animate-fade-in">
            <button
              onClick={(e) => { e.stopPropagation(); onRename(); setIsOpen(false) }}
              className="flex items-center gap-2 w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
            >
              <Pencil size={13} className="text-gray-400" />
              <span>重命名</span>
            </button>
            <button
              onClick={(e) => { e.stopPropagation(); onDelete(); setIsOpen(false) }}
              className="flex items-center gap-2 w-full px-4 py-2 text-sm text-danger-600 hover:bg-danger-50 transition-colors"
            >
              <Trash2 size={13} />
              <span>删除</span>
            </button>
          </div>
        </>
      )}
    </div>
  )
}

function ProjectHeaderMenu({ onArchive }: { onArchive: () => void }) {
  const [isOpen, setIsOpen] = useState(false)
  
  return (
    <div className="relative group">
      <button 
        onClick={(e) => { e.stopPropagation(); setIsOpen(!isOpen) }}
        className="p-1.5 text-gray-400 hover:text-gray-700 hover:bg-gray-100 rounded-md transition-colors duration-200"
      >
        <MoreVertical size={16} />
      </button>
      {isOpen && (
        <>
          <div className="fixed inset-0 z-10" onClick={() => setIsOpen(false)} />
          <div className="absolute right-0 top-full mt-1 bg-white rounded-xl border border-gray-100 shadow-xl shadow-gray-900/10 z-20 min-w-[140px] py-1 animate-fade-in">
            <button
              onClick={(e) => { e.stopPropagation(); onArchive(); setIsOpen(false) }}
              className="flex items-center gap-2 w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
            >
              <Archive size={13} className="text-gray-400" />
              <span>归档项目</span>
            </button>
          </div>
        </>
      )}
    </div>
  )
}

export default function ProjectDetail() {
  const { id: projectId, sessionId: urlSessionId } = useParams()
  const id = projectId
  const location = useLocation()
  const navigate = useNavigate()
  const { 
    currentProject,
    projects,
    sessions,
    fetchProjects,
    fetchSessions,
    fetchMessagesBySession,
    createSession,
    updateSession,
    deleteSession,
    messages, 
    installedSkills,
    recommendedSkills,
    loading,
    fetchProject,
    fetchMessages,
    fetchInstalledSkills,
    fetchRecommendedSkills,
    sendMessageStream,
    sendW6PageFromOutlineStream,
    isStreaming,
    resources,
    fetchResources,
    createResource,
    updateResource,
    deleteResource,
    setCurrentProject,
    updateProject,
    deleteProject,
    createProject,
    uploadResource
  } = useAppStore()
  
  const [activeMainTab, setActiveMainTab] = useState<MainTabType>('chat')
  const [viewingResource, setViewingResource] = useState<{id: string, name: string, type?: string, content?: string} | null>(null)
  const [isNoteModalOpen, setIsNoteModalOpen] = useState(false)
  const [noteForm, setNoteForm] = useState({ title: '', content: '' })
  const [isEditingResource, setIsEditingResource] = useState(false)
  const [editContent, setEditContent] = useState('')
  const [activeResourceTab, setActiveResourceTab] = useState<ResourceType>('documents')
  const [activeDocumentId, setActiveDocumentId] = useState<string | null>(null)
  const [activeStudioTool, setActiveStudioTool] = useState<string | null>(null)
  const [isLeftCollapsed, setIsLeftCollapsed] = useState(false)
  const [leftWidth, setLeftWidth] = useState(280)
  const [isRightCollapsed, setIsRightCollapsed] = useState(true)
  const [rightWidth, setRightWidth] = useState(280)

  // 拖拽相关状态
  const startDragLeft = (e: React.MouseEvent) => {
    e.preventDefault();
    const startX = e.pageX;
    const startWidth = leftWidth;

    const onMouseMove = (moveEvent: MouseEvent) => {
      const newWidth = Math.max(200, Math.min(600, startWidth + (moveEvent.pageX - startX)));
      setLeftWidth(newWidth);
    };

    const onMouseUp = () => {
      document.removeEventListener('mousemove', onMouseMove);
      document.removeEventListener('mouseup', onMouseUp);
      document.body.style.cursor = 'default';
    };

    document.addEventListener('mousemove', onMouseMove);
    document.addEventListener('mouseup', onMouseUp);
    document.body.style.cursor = 'col-resize';
  };

  const startDragRight = (e: React.MouseEvent) => {
    e.preventDefault();
    const startX = e.pageX;
    const startWidth = rightWidth;

    const onMouseMove = (moveEvent: MouseEvent) => {
      const newWidth = Math.max(200, Math.min(600, startWidth - (moveEvent.pageX - startX)));
      setRightWidth(newWidth);
    };

    const onMouseUp = () => {
      document.removeEventListener('mousemove', onMouseMove);
      document.removeEventListener('mouseup', onMouseUp);
      document.body.style.cursor = 'default';
    };

    document.addEventListener('mousemove', onMouseMove);
    document.addEventListener('mouseup', onMouseUp);
    document.body.style.cursor = 'col-resize';
  };

  const [isUploading, setIsUploading] = useState(false)
  const { setSidebarCollapsed } = useSidebarStore()
  const { addToast } = useToast()
  
  // 进入项目详情时，收起全局导航栏
  useEffect(() => {
    setSidebarCollapsed(true)
    return () => { setSidebarCollapsed(false) }
  }, [])
  
  // 从主页传递的初始消息（只要发一次就失效）
  const locationState = location.state as any;
  const initialMessage = locationState?.initialMessage || '';
  const autoSendFromState = locationState?.startChat || false;
  // 记录“已经发送过的主题项目ID”，防止跳去别的项目还发
  const hasAutoSentForProject = useRef<string | null>(null);
  
  const [isInitializing, setIsInitializing] = useState(true)
  const hasRedirected = useRef(false)

  // 无 session 时：加载项目与会话后重定向到第一个会话或新建
  useEffect(() => {
    if (!id || urlSessionId) return
    let cancelled = false
    const run = async () => {
      await fetchProject(id)
      await fetchSessions(id)
      if (cancelled) return
      const sessList = useAppStore.getState().sessions
      if (sessList.length > 0 && !hasRedirected.current) {
        hasRedirected.current = true
        navigate(`/boards/${id}/sessions/${sessList[0].id}`, { replace: true })
      } else {
        try {
          const newSess = await createSession(id, '新对话')
          if (!cancelled && !hasRedirected.current) {
            hasRedirected.current = true
            navigate(`/boards/${id}/sessions/${newSess.id}`, { replace: true })
          }
        } catch (_) {}
      }
    }
    run()
    return () => { cancelled = true }
  }, [id, urlSessionId, fetchProject, fetchSessions, createSession, navigate])

  // 有 projectId + sessionId 时：加载项目、会话列表、该会话消息、资源
  useEffect(() => {
    if (id && urlSessionId) {
      setIsInitializing(true)
      hasRedirected.current = false
      Promise.all([
        fetchProject(id),
        fetchProjects(),
        fetchSessions(id),
        fetchMessagesBySession(id, urlSessionId),
        fetchResources(id),
        fetchInstalledSkills(),
        fetchRecommendedSkills()
      ]).finally(() => {
        setIsInitializing(false)
        if (autoSendFromState && initialMessage && hasAutoSentForProject.current !== id) {
          hasAutoSentForProject.current = id
          window.history.replaceState({}, document.title, window.location.pathname)
          setTimeout(() => {
            handleSendMessage(initialMessage, 'chat', null, [])
          }, 100)
        }
      })
    }
    return () => {
      if (!urlSessionId) setCurrentProject(null)
    }
  }, [id, urlSessionId])


  const handleProjectRename = async () => {
    if (!id || !currentProject) return
    const newName = prompt(`重命名对话:`, currentProject.name)
    if (newName && newName !== currentProject.name) {
      await updateProject(id, { name: newName })
      fetchProject(id)
        fetchProjects()
    }
  }

  const handleProjectArchive = async () => {
    if (!id || !currentProject) return
    if (confirm(`确定要归档当前对话 "${currentProject.name}" 吗？`)) {
      await updateProject(id, { status: 'archived' })
      addToast('success', '对话已归档')
      fetchProjects()
      navigate('/')
    }
  }

  // 发送消息
  const handleSendMessage = async (message: string, mode: string, skillId: string | null, attachments: Attachment[], model?: string) => {
    if (!id) return
    let sendingMessage = message
    
    // 1. 真上传本地文件附件
    const localAttachments = attachments.filter(a => a.type === 'local' && a.file)
    if (localAttachments.length > 0) {
      addToast('info', '正在上传附件...')
      try {
        const uploadedInfos = []
        for (const att of localAttachments) {
          const res = await uploadResource(id, att.file!)
          uploadedInfos.push(`[${res.name || att.name}](${res.url || 'resource:' + res.id})`)
        }
        sendingMessage += `\n\nAttachments:\n${uploadedInfos.join('\n')}`
        fetchResources(id)
        addToast('success', '附件上传成功')
      } catch (err) {
        console.error('上传附件失败:', err)
        addToast('error', '附件上传失败')
      }
    }
    
    // 2. 引用的资料库文件
    const libraryAttachments = attachments.filter(a => a.type === 'library')
    if (libraryAttachments.length > 0) {
      const libRefs = libraryAttachments.map(a => `[${a.name}](resource:${a.id})`)
      sendingMessage += `\n\nReferences:\n${libRefs.join('\n')}`
    }

    // 3. 如果当前技能是“动态讲义”，走 W6 流式生成：聊天框实时显示进度，完成后在右侧输出栏展示
    if (skillId && id) {
      const selectedSkill = installedSkills.find(s => s.id === skillId)
      if (selectedSkill && selectedSkill.name.includes('动态讲义')) {
        try {
          setIsRightCollapsed(false)
          await sendW6PageFromOutlineStream(
            id,
            {
              title: sendingMessage.split('\n')[0] || selectedSkill.name || '动态讲义网页',
              outline: sendingMessage,
            },
            {
              onResult: (resource) => {
                addToast('success', '网页已生成，请查看右侧输出内容')
                if (resource?.id) {
                  setViewingResource({
                    id: resource.id,
                    name: resource.name || '动态讲义',
                    type: resource.type || 'html_page',
                    content: resource.content,
                  })
                }
              },
              onError: (msg) => addToast('error', msg || '生成网页失败'),
            }
          )
        } catch (err) {
          console.error(err)
          addToast('error', (err as any)?.message || '生成网页失败')
        }
        return
      }
    }

    await sendMessageStream(id, urlSessionId ?? undefined, sendingMessage, skillId || undefined, undefined, model, mode)
  }
  
  // 技能转换
  const skills = installedSkills.map(s => ({
    id: s.id,
    name: s.name,
    icon: s.icon || '📦'
  }))
  
  const recSkills = recommendedSkills.map(s => ({
    id: s.id,
    name: s.name,
    icon: s.icon || '📦'
  }))
  
  // 消息转换
  const chatMessages: ChatMessage[] = messages.map(m => ({
    id: m.id,
    role: (m.role === 'system' ? 'assistant' : m.role) as 'user' | 'assistant',
    content: m.content,
    thinkingTime: m.role === 'assistant' ? 1 : undefined
  }))
  
  // 资料库文件
  const libraryFiles = [
    { id: 'l1', name: '产品需求文档.pdf' },
    { id: 'l2', name: '设计规范.docx' },
    { id: 'l3', name: '用户调研报告.pdf' },
  ]
  
  // 资源分类
  const docResources = resources.filter(r => r.type === 'document' || r.type === 'pdf')
  const linkResources = resources.filter(r => r.type === 'link')
  const noteResources = resources.filter(r => r.type === 'note' || r.type === 'text')
  const outputResources = resources.filter(r => r.type === 'output' || r.type === 'html_page')
  const isViewingOutput = viewingResource && outputResources.some(r => r.id === viewingResource.id)
  const activeDocument = activeDocumentId ? docResources.find(d => d.id === activeDocumentId) : null

  const studioTools = [
    { id: 'summary', label: '摘要', color: 'from-emerald-100 to-emerald-50', textColor: 'text-emerald-700' },
    { id: 'study_guide', label: '学习指南', color: 'from-indigo-100 to-indigo-50', textColor: 'text-indigo-700' },
    { id: 'podcast', label: '播客', color: 'from-purple-100 to-purple-50', textColor: 'text-purple-700' },
    { id: 'mind_map', label: '思维导图', color: 'from-sky-100 to-sky-50', textColor: 'text-sky-700' },
    { id: 'slides', label: '演示文稿', color: 'from-amber-100 to-amber-50', textColor: 'text-amber-700' },
    { id: 'infographic', label: '信息图表', color: 'from-rose-100 to-rose-50', textColor: 'text-rose-700' },
    { id: 'faq', label: '常见问题', color: 'from-teal-100 to-teal-50', textColor: 'text-teal-700' },
    { id: 'timeline', label: '时间线', color: 'from-cyan-100 to-cyan-50', textColor: 'text-cyan-700' },
    { id: 'report', label: '报告文档', color: 'from-slate-100 to-slate-50', textColor: 'text-slate-700' },
    { id: 'flashcards', label: '学习卡片', color: 'from-pink-100 to-pink-50', textColor: 'text-pink-700' },
    { id: 'quiz', label: '测验', color: 'from-lime-100 to-lime-50', textColor: 'text-lime-700' },
  ] as const

  const resourceTabs = [
    { key: 'documents' as ResourceType, label: '文档', icon: FileText, count: docResources.length },
    { key: 'links' as ResourceType, label: '链接', icon: LinkIcon, count: linkResources.length },
    { key: 'notes' as ResourceType, label: '笔记', icon: StickyNote, count: noteResources.length },
  ]
  
  const handleAddLink = async () => {
    if (!id) return;
    const url = prompt('请输入你要添加的网页链接 (例如: https://example.com):', '');
    if (!url) return;
    try {
      addToast('info', '正在抓取链接内容...');
      await createResource(id, { type: 'link', name: url, url: url });
      addToast('success', '链接添加成功');
      fetchResources(id);
    } catch (err) {
      console.error(err);
      addToast('error', '添加链接失败');
    }
  }

  const handleAddNote = async () => {
    if (!id) return;
    const name = prompt('笔记标题:', '新笔记');
    if (!name) return;
    try {
      await createResource(id, { type: 'note', name: name, content: '' });
      fetchResources(id);
    } catch (err) {
      console.error(err);
      addToast('error', '新建笔记失败');
    }
  }

  const handleRename = async (type: string, resId: string) => {
    if (!id) return;
    const resource = resources.find(r => r.id === resId);
    if (!resource) return;
    const newName = prompt(`重命名:`, resource.name);
    if (newName && newName !== resource.name) {
      try {
        await updateResource(id, resId, { name: newName });
        fetchResources(id);
      } catch (err) {
        addToast('error', '重命名失败');
      }
    }
  }
  
  const handleDelete = async (type: string, resId: string) => {
    if(!id) return;
    if(confirm('确定要删除此资源吗？')) {
      try { 
        await deleteResource(id, resId); 
        fetchResources(id);
        addToast('success', '已删除');
      } catch(err) { 
        console.error(err); 
        addToast('error', '删除失败');
      }
    }
  }

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!id || !e.target.files || e.target.files.length === 0) return
    const file = e.target.files[0]
    
    // File format check
    const allowedExtensions = ['.txt', '.md', '.pdf', '.doc', '.docx'];
    const fileName = file.name.toLowerCase();
    const isAllowed = allowedExtensions.some(ext => fileName.endsWith(ext));
    
    if (!isAllowed) {
        addToast('error', '不支持的文件格式。仅支持 txt, md, pdf, doc, docx。');
        e.target.value = '';
        return;
    }

    // File size check (e.g. max 10MB limit)
    const MAX_SIZE = 10 * 1024 * 1024;
    if (file.size > MAX_SIZE) {
        addToast('error', '文件大小不可超过 10MB');
        e.target.value = '';
        return;
    }

    try {
      setIsUploading(true)
      addToast('info', '文档上传与解析中，请稍候...', 5000)
      await uploadResource(id, file)
      await fetchResources(id)
      addToast('success', '文档已成功解析入库')
    } catch (err: any) {
      console.error(err)
      addToast('error', err.message || '上传失败，请重试')
    } finally {
      setIsUploading(false)
      e.target.value = ''
    }
}
  
  return (
    <div className="flex flex-col h-screen bg-white">
      {/* 顶部栏：极简，高度 48px */}
      <header
        className="flex items-center justify-between bg-white border-b border-gray-100 flex-shrink-0"
        style={{ height: '48px', paddingLeft: '16px', paddingRight: '16px' }}
      >
        {/* 左侧：返回主页图标 */}
        <Link
          to="/"
          className="flex items-center gap-1.5 text-sm font-bold text-gray-400 hover:text-indigo-600 transition-colors duration-200 px-2 py-1 rounded-md hover:bg-gray-100"
          title="返回主页"
        >
          <Home size={18} />
        </Link>

        {/* 中间：项目名称 */}
        <div className="flex items-center gap-1 group cursor-pointer" onClick={handleProjectRename} title="点击修改项目名称">
          <span className="text-sm font-semibold text-gray-900 truncate max-w-xs">
            {currentProject?.name || '项目名称'}
          </span>
          <Pencil size={12} className="text-gray-300 group-hover:text-indigo-500 transition-colors" />
        </div>

        {/* 右侧：菜单 */}
        <ProjectHeaderMenu onArchive={handleProjectArchive} />
      </header>

      {/* 三栏主体 */}
      <div className="flex flex-1 overflow-hidden">

        {/* ── 左侧资料栏 ── */}
        <aside
          className="flex flex-col bg-white flex-shrink-0 overflow-hidden relative"
          style={{
            width: isLeftCollapsed ? '48px' : `${leftWidth}px`,
            transition: isLeftCollapsed ? 'width 200ms cubic-bezier(0.4,0,0.2,1)' : 'none',
          }}
        >
          {isLeftCollapsed ? (
            /* 收起态：展开按钮 + 文字标签 */
            <div className="flex flex-col items-center gap-2 pt-3 border-r border-gray-100 h-full" style={{ width: '48px' }}>
              <button
                onClick={() => setIsLeftCollapsed(false)}
                className="flex items-center justify-center w-8 h-8 rounded-full bg-gray-100 hover:bg-primary-50 hover:text-primary-600 transition-colors duration-200 flex-shrink-0 text-gray-500"
                title="展开资料栏"
              >
                <ChevronRight size={15} />
              </button>
              <span
                className="text-[10px] text-gray-400 cursor-pointer hover:text-primary-600 transition-colors whitespace-nowrap select-none"
                style={{ writingMode: 'vertical-rl' }}
                onClick={() => setIsLeftCollapsed(false)}
              >
                项目资料
              </span>
            </div>
          ) : (
            /* 展开态 */
            <div className="flex flex-col flex-1 overflow-hidden border-r border-gray-100" style={{ width: `${leftWidth}px` }}>
              {/* Tab 行 */}
              <div className="flex items-center border-b border-gray-100 flex-shrink-0">
                <button
                  onClick={() => setActiveMainTab('chat')}
                  className={cn(
                    'flex-1 py-2.5 text-sm font-medium transition-colors duration-200 border-b-2',
                    activeMainTab === 'chat'
                      ? 'border-indigo-500 text-indigo-600'
                      : 'border-transparent text-gray-400 hover:text-gray-700'
                  )}
                >
                  对话
                </button>
                <button
                  onClick={() => setActiveMainTab('resources')}
                  className={cn(
                    'flex-1 py-2.5 text-sm font-medium transition-colors duration-200 border-b-2',
                    activeMainTab === 'resources'
                      ? 'border-indigo-500 text-indigo-600'
                      : 'border-transparent text-gray-400 hover:text-gray-700'
                  )}
                >
                  资料
                </button>
                {/* 收起按钮 */}
                <button
                  onClick={() => setIsLeftCollapsed(true)}
                  className="flex items-center justify-center w-7 h-7 rounded-full bg-gray-100 hover:bg-gray-200 transition-colors duration-200 flex-shrink-0 mr-2"
                  title="收起资料栏"
                >
                  <ChevronLeft size={14} className="text-gray-500" />
                </button>
              </div>

              {/* 内容区 */}
              <div className="flex-1 overflow-y-auto">
                {/* 资料 tab */}
                {activeMainTab === 'resources' && (
                  <div>
                    {/* 二级 tab：文档 / 链接 / 笔记 */}
                    <div className="flex border-b border-gray-100 bg-gray-50/60 sticky top-0 z-10">
                      {resourceTabs.map((tab) => (
                        <button
                          key={tab.key}
                          onClick={() => setActiveResourceTab(tab.key)}
                          className={cn(
                            'flex-1 flex items-center justify-center gap-1 py-2.5 text-xs font-medium transition-colors duration-200 border-b-2',
                            activeResourceTab === tab.key
                              ? 'border-indigo-500 text-indigo-600'
                              : 'border-transparent text-gray-400 hover:text-gray-600'
                          )}
                        >
                          <tab.icon size={12} />
                          <span>{tab.label}</span>
                        </button>
                      ))}
                    </div>

                    <div className="p-3 space-y-2">
                      {activeResourceTab === 'documents' && (
                        <>
                          {activeDocument ? (
                            <div className="flex flex-col gap-3">
                              <div className="flex items-center justify-between">
                                <div className="flex items-center gap-2 min-w-0">
                                  <div className="p-1.5 bg-blue-50 rounded-md flex-shrink-0">
                                    <FileText size={14} className="text-blue-400" />
                                  </div>
                                  <p className="text-xs font-medium text-gray-800 truncate">
                                    {activeDocument.name}
                                  </p>
                                </div>
                                <button
                                  onClick={() => setActiveDocumentId(null)}
                                  className="flex items-center justify-center w-6 h-6 rounded-full bg-gray-100 hover:bg-gray-200 text-gray-500 transition-colors"
                                  title="返回文档列表"
                                >
                                  <ArrowLeft size={14} />
                                </button>
                              </div>
                              <div className="rounded-lg border border-gray-100 bg-white px-3 py-4 text-xs text-gray-500 leading-relaxed">
                                <p className="mb-1 font-medium text-gray-700">文档预览（占位）</p>
                                <p className="text-gray-400">
                                  这里将展示「{activeDocument.name}」的详细内容和总结，现在仅为交互占位区域。
                                </p>
                              </div>
                            </div>
                          ) : (
                            <>
                              {docResources.length > 0 ? docResources.map((doc) => (
                                <div
                                  key={doc.id}
                                  onClick={() => setActiveDocumentId(doc.id)}
                                  className="group flex items-center gap-3 p-2.5 bg-white hover:bg-gray-50 border border-gray-100 hover:border-gray-200 rounded-lg transition-all duration-200 cursor-pointer"
                                >
                                  <div className="p-1.5 bg-blue-50 rounded-md flex-shrink-0">
                                    <FileText size={14} className="text-blue-400" />
                                  </div>
                                  <div className="flex-1 min-w-0">
                                    <p className="text-xs font-medium text-gray-700 truncate">{doc.name}</p>
                                    <p className="text-xs text-gray-400 mt-0.5">{doc.size || '未知大小'}</p>
                                  </div>
                                  <MoreMenu onRename={() => handleRename('document', doc.id)} onDelete={() => handleDelete('document', doc.id)} />
                                </div>
                              )) : (
                                <div className="text-center py-8">
                                  <FileText size={28} className="text-gray-200 mx-auto mb-2" />
                                  <p className="text-xs text-gray-400">暂无文档</p>
                                </div>
                              )}
                              <button
                                onClick={() => document.getElementById('file-upload')?.click()}
                                className="flex items-center justify-center gap-1.5 w-full py-2.5 text-xs text-gray-400 hover:text-gray-600 bg-gray-50 hover:bg-gray-100 border border-dashed border-gray-200 hover:border-gray-300 rounded-lg transition-colors duration-200"
                                disabled={isUploading}
                              >
                                {isUploading ? (
                                  <span className="flex items-center gap-1.5">
                                    <span className="w-3 h-3 border-2 border-gray-300 border-t-gray-500 rounded-full animate-spin" />
                                    <span>上传中...</span>
                                  </span>
                                ) : (
                                  <>
                                    <Upload size={13} />
                                    <span>上传文档</span>
                                  </>
                                )}
                              </button>
                              <input type="file" id="file-upload" accept=".txt,.md,.pdf,.doc,.docx" onChange={handleUpload} className="hidden" />
                            </>
                          )}
                        </>
                      )}

                      {activeResourceTab === 'links' && (
                        <>
                          {linkResources.length > 0 ? linkResources.map((link) => (
                            <div
                              key={link.id}
                              onClick={() => {
                                setViewingResource({
                                  id: link.id,
                                  name: link.name,
                                  type: link.type,
                                  content: (link as any).content,
                                })
                                setIsRightCollapsed(false)
                                setIsEditingResource(false)
                                setEditContent((link as any).content || '')
                              }}
                              className="group flex items-center gap-3 p-2.5 bg-white hover:bg-gray-50 border border-gray-100 hover:border-gray-200 rounded-lg transition-all duration-200 cursor-pointer"
                            >
                              <div className="p-1.5 bg-emerald-50 rounded-md flex-shrink-0">
                                <LinkIcon size={14} className="text-emerald-400" />
                              </div>
                              <div className="flex-1 min-w-0">
                                <p className="text-xs font-medium text-gray-700 truncate">{link.name}</p>
                                <p className="text-xs text-gray-400 mt-0.5 truncate">{link.url || '无链接'}</p>
                              </div>
                              <MoreMenu onRename={() => handleRename('link', link.id)} onDelete={() => handleDelete('link', link.id)} />
                            </div>
                          )) : (
                            <div className="text-center py-8">
                              <LinkIcon size={28} className="text-gray-200 mx-auto mb-2" />
                              <p className="text-xs text-gray-400">暂无链接</p>
                            </div>
                          )}
                          <button onClick={handleAddLink} className="flex items-center justify-center gap-1.5 w-full py-2.5 text-xs text-gray-400 hover:text-gray-600 bg-gray-50 hover:bg-gray-100 border border-dashed border-gray-200 hover:border-gray-300 rounded-lg transition-colors duration-200">
                            <Plus size={13} />
                            <span>添加链接</span>
                          </button>
                        </>
                      )}

                      {activeResourceTab === 'notes' && (
                        <>
                          {noteResources.length > 0 ? noteResources.map((note) => (
                            <div
                              key={note.id}
                              onClick={() => {
                                setViewingResource({
                                  id: note.id,
                                  name: note.name,
                                  type: note.type,
                                  content: note.content,
                                })
                                setIsRightCollapsed(false)
                                setIsEditingResource(false)
                                setEditContent(note.content || '')
                              }}
                              className="group flex items-start gap-3 p-2.5 bg-white hover:bg-gray-50 border border-gray-100 hover:border-gray-200 rounded-lg transition-all duration-200 cursor-pointer"
                            >
                              <div className="p-1.5 bg-amber-50 rounded-md flex-shrink-0 mt-0.5">
                                <StickyNote size={14} className="text-amber-400" />
                              </div>
                              <div className="flex-1 min-w-0">
                                <p className="text-xs font-medium text-gray-700">{note.name}</p>
                                <p className="text-xs text-gray-400 mt-1 line-clamp-2">{note.content || '无内容'}</p>
                              </div>
                              <MoreMenu onRename={() => handleRename('note', note.id)} onDelete={() => handleDelete('note', note.id)} />
                            </div>
                          )) : (
                            <div className="text-center py-8">
                              <StickyNote size={28} className="text-gray-200 mx-auto mb-2" />
                              <p className="text-xs text-gray-400">暂无笔记</p>
                            </div>
                          )}
                          <button onClick={handleAddNote} className="flex items-center justify-center gap-1.5 w-full py-2.5 text-xs text-gray-400 hover:text-gray-600 bg-gray-50 hover:bg-gray-100 border border-dashed border-gray-200 hover:border-gray-300 rounded-lg transition-colors duration-200">
                            <Plus size={13} />
                            <span>新建笔记</span>
                          </button>
                        </>
                      )}
                    </div>
                  </div>
                )}

                {/* 对话历史 tab：当前项目下的会话列表 */}
                {activeMainTab === 'chat' && (
                  <div className="p-3">
                    <div className="flex items-center justify-between mb-3">
                      <p className="text-xs font-medium text-gray-400 uppercase tracking-wider">对话管理</p>
                      <button 
                        onClick={async () => {
                          if (!id) return
                          const sess = await createSession(id, '新对话')
                          if (sess?.id) navigate(`/boards/${id}/sessions/${sess.id}`)
                        }}
                        className="p-1 text-gray-400 hover:text-indigo-600 hover:bg-indigo-50 rounded transition-colors"
                        title="新建对话"
                      >
                        <Plus size={14} />
                      </button>
                    </div>
                    <div className="space-y-1">
                      {sessions.filter(s => s.project_id === id).map(s => {
                        const isActive = s.id === urlSessionId
                        return (
                          <div 
                            key={s.id}
                            onClick={() => !isActive && navigate(`/boards/${id}/sessions/${s.id}`)}
                            className={cn(
                              "group relative flex items-center justify-between p-2.5 rounded-lg border transition-colors cursor-pointer",
                              isActive 
                                ? "bg-indigo-50 border-indigo-100" 
                                : "bg-white border-transparent hover:bg-gray-50"
                            )}
                          >
                            <div className="flex items-center gap-2.5 min-w-0 pr-6">
                              <div className={cn(
                                "p-1.5 rounded-md shadow-sm shrink-0",
                                isActive ? "bg-white text-indigo-500" : "bg-gray-100 text-gray-400 group-hover:bg-white"
                              )}>
                                <MessageCircle size={14} />
                              </div>
                              <div className="min-w-0">
                                <p className={cn(
                                  "text-xs font-medium truncate",
                                  isActive ? "text-indigo-900" : "text-gray-700"
                                )}>{s.title}</p>
                              </div>
                            </div>
                            <div className={cn("absolute right-2 opacity-0 group-hover:opacity-100 transition-opacity", isActive ? "opacity-100" : "")}>
                              <MoreMenu 
                                onRename={async () => {
                                  const newName = prompt('重命名对话:', s.title)
                                  if (newName && newName !== s.title && id) {
                                    await updateSession(id, s.id, newName)
                                    fetchSessions(id)
                                  }
                                }} 
                                onDelete={async () => {
                                  if (!id || !confirm('确定要删除这条对话吗？')) return
                                  await deleteSession(id, s.id)
                                  fetchSessions(id)
                                  if (isActive) {
                                    const remaining = useAppStore.getState().sessions.filter(x => x.project_id === id && x.id !== s.id)
                                    if (remaining.length > 0) {
                                      navigate(`/boards/${id}/sessions/${remaining[0].id}`, { replace: true })
                                    } else {
                                      const newSess = await createSession(id, '新对话')
                                      if (newSess?.id) navigate(`/boards/${id}/sessions/${newSess.id}`, { replace: true })
                                    }
                                  }
                                }} 
                              />
                            </div>
                          </div>
                        )
                      })}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
          {/* 左侧可拖拽手柄 */}
          {!isLeftCollapsed && (
            <div
              className="absolute top-0 right-0 w-1 h-full cursor-col-resize hover:bg-indigo-400 active:bg-indigo-500 z-50 transition-colors"
              onMouseDown={startDragLeft}
            />
          )}
        </aside>

        {/* ── 中间对话区 ── */}
        <div className="flex flex-1 flex-col min-w-0 overflow-hidden">
          {/* 中间顶栏：高度 44px */}
          <div
            className="flex items-center flex-shrink-0 border-b border-gray-100 px-3"
            style={{ height: '44px' }}
          >
            {/* 左侧：切换左栏按钮 */}
            <button
              onClick={() => setIsLeftCollapsed(v => !v)}
              className={cn(
                "flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium transition-all duration-200",
                isLeftCollapsed
                  ? "bg-primary-50 text-primary-600 hover:bg-primary-100"
                  : "text-gray-400 hover:text-gray-700 hover:bg-gray-100"
              )}
              title={isLeftCollapsed ? '展开资料栏' : '收起资料栏'}
            >
              {isLeftCollapsed ? <PanelLeft size={14} /> : <PanelLeftClose size={14} />}
              {isLeftCollapsed && <span>项目资料</span>}
            </button>

            {/* 中间：留空，保持干净 */}
            <div className="flex-1" />

            {/* 右侧：输出按钮 */}
            <button
              onClick={() => setIsRightCollapsed(v => !v)}
              className={cn(
                'flex items-center gap-1.5 transition-all duration-200 rounded-lg px-3 py-1.5 text-xs font-medium',
                isRightCollapsed
                  ? 'bg-primary-50 text-primary-600 hover:bg-primary-100'
                  : 'bg-gray-900 text-white hover:bg-gray-800'
              )}
              title={isRightCollapsed ? '展开输出栏' : '收起输出栏'}
            >
              <FileOutput size={13} />
              <span>输出内容</span>
            </button>
          </div>

          {/* AIChatBox 占满剩余高度（无 session 时显示加载，等待重定向到会话） */}
          <div className="flex-1 overflow-hidden">
            {!urlSessionId && id ? (
              <div className="flex-1 flex items-center justify-center">
                <div className="w-8 h-8 border-2 border-gray-200 border-t-primary-600 rounded-full animate-spin"></div>
              </div>
            ) : isInitializing ? (
              <div className="flex-1 flex items-center justify-center">
                <div className="w-8 h-8 border-2 border-gray-200 border-t-primary-600 rounded-full animate-spin"></div>
              </div>
            ) : (
            <AIChatBox
              messages={chatMessages}
              skills={skills}
              recommendedSkills={recSkills}
              libraryFiles={libraryFiles}
              onSendMessage={handleSendMessage}
              autoSend={false}
              defaultInputValue={""}
              onCopy={(content) => navigator.clipboard.writeText(content).then(() => addToast('success', '已复制到剪贴板'))}
              onRegenerate={() => addToast('info', '正在准备重新生成...')}
              onSaveAsDocument={async (content) => {
                if (id) {
                  const defaultName = 'AI 提取 (' + new Date().toLocaleTimeString() + ')'
                  const name = prompt('为这段抽取的知识命名:', defaultName)
                  if (!name) return
                  await createResource(id, { type: 'output', name, content })
                  fetchResources(id)
                }
              }}
              autoFocus={true}
              isStreaming={isStreaming}
            />
            )}
          </div>
        </div>

        {/* ── 右侧输出栏 ── */}
        <aside
          className="flex flex-col bg-white border-l border-gray-100 flex-shrink-0 overflow-hidden relative"
          style={{
            width: isRightCollapsed ? '0px' : `${rightWidth}px`,
            transition: isRightCollapsed ? 'width 200ms cubic-bezier(0.4,0,0.2,1)' : 'none',
          }}
        >
          {/* 右侧可拖拽手柄 */}
          {!isRightCollapsed && (
            <div
              className="absolute top-0 left-0 w-1 h-full cursor-col-resize hover:bg-indigo-400 active:bg-indigo-500 z-50 transition-colors"
              onMouseDown={startDragRight}
            />
          )}

          {!isRightCollapsed && (
            <div className="flex flex-col flex-1 overflow-hidden" style={{ width: `${rightWidth}px` }}>
              {/* 顶部：标题 + 操作 + 关闭 */}
              <div
                className="flex items-center justify-between flex-shrink-0 border-b border-gray-100 px-4"
                style={{ height: '44px' }}
              >
                <span className="text-sm font-semibold text-gray-800">
                  Studio
                </span>
                <button
                  onClick={() => {
                    setIsRightCollapsed(true)
                  }}
                  className="text-gray-400 hover:text-gray-600 transition-colors duration-200"
                  title="收起"
                >
                  <X size={15} />
                </button>
              </div>

              {/* Studio 功能网格 */}
              <div className="flex-shrink-0 border-b border-gray-100 px-3 py-3 bg-gray-50/60">
                <div className="grid grid-cols-2 gap-2">
                  {studioTools.map(tool => (
                    <button
                      key={tool.id}
                      onClick={() => {
                        setActiveStudioTool(tool.id)
                        addToast('info', `「${tool.label}」功能暂为占位，将基于资料生成对应内容`)
                      }}
                      className={cn(
                        'relative flex items-center justify-between px-3 py-2 rounded-xl text-xs font-medium text-left shadow-sm transition-all duration-150',
                        'bg-gradient-to-br',
                        tool.color,
                        activeStudioTool === tool.id
                          ? 'ring-2 ring-primary-500/60 shadow-md'
                          : 'hover:shadow-md hover:-translate-y-0.5'
                      )}
                    >
                      <span className={cn('truncate', tool.textColor)}>{tool.label}</span>
                      <span className="ml-2 text-[10px] text-gray-400">AI</span>
                    </button>
                  ))}
                </div>
              </div>

              {/* 内容区域：输出列表 + 预览 或 单个资料预览 */}
              <div className="flex-1 min-h-0 flex flex-col">
                {isViewingOutput ? (
                  <>
                    <div className="flex-shrink-0 overflow-y-auto p-3 space-y-2 border-b border-gray-100" style={{ maxHeight: '45%' }}>
                      {outputResources.map((output) => (
                        <div
                          key={output.id}
                          onClick={() => {
                            setViewingResource({
                              id: output.id,
                              name: output.name,
                              type: output.type,
                              content: output.content,
                            })
                            setIsEditingResource(false)
                            setEditContent(output.content || '')
                          }}
                          className={cn(
                            'cursor-pointer group flex items-center gap-3 p-2.5 rounded-lg transition-all duration-200',
                            viewingResource?.id === output.id
                              ? 'bg-indigo-50 border border-indigo-200'
                              : 'bg-white hover:bg-gray-50 border border-gray-100 hover:border-gray-200'
                          )}
                        >
                          <div className="p-1.5 bg-indigo-50 rounded-md flex-shrink-0">
                            <FileOutput size={14} className="text-indigo-400" />
                          </div>
                          <div className="flex-1 min-w-0">
                            <p className="text-xs font-medium text-gray-700 truncate">{output.name}</p>
                            <p className="text-xs text-gray-400">{output.type === 'html_page' ? '网页' : '输出文档'}</p>
                          </div>
                          <MoreMenu onRename={() => handleRename('output', output.id)} onDelete={() => handleDelete('output', output.id)} />
                        </div>
                      ))}
                    </div>
                    {viewingResource && outputResources.some(r => r.id === viewingResource.id) ? (
                      <div className="flex-1 min-h-0 flex flex-col bg-gray-50/50">
                        <div className="flex items-center justify-between flex-shrink-0 px-3 py-2 border-b border-gray-100 bg-white">
                          <span className="text-sm font-medium text-gray-800 truncate">{viewingResource.name}</span>
                          <div className="flex items-center gap-1.5">
                            {viewingResource.type === 'html_page' && viewingResource.content && (
                              <button
                                onClick={() => {
                                  const win = window.open('', '_blank')
                                  if (win) {
                                    win.document.open()
                                    win.document.write(viewingResource.content || '')
                                    win.document.close()
                                  }
                                }}
                                className="text-xs px-2 py-1 rounded-md border border-gray-200 text-gray-600 hover:text-gray-800 hover:border-gray-300"
                                title="在新标签页预览网页"
                              >
                                新标签预览
                              </button>
                            )}
                            <button
                              onClick={() => setViewingResource(null)}
                              className="text-xs text-gray-500 hover:text-gray-700 p-1"
                              title="关闭预览"
                            >
                              <X size={14} />
                            </button>
                          </div>
                        </div>
                        <div className="flex-1 min-h-0 overflow-hidden rounded-b-lg">
                          {viewingResource.type === 'html_page' ? (
                            <iframe
                              title={viewingResource.name}
                              className="w-full h-full border-0 bg-white rounded-b-lg shadow-inner"
                              srcDoc={viewingResource.content || ''}
                            />
                          ) : (
                            <div className="h-full overflow-y-auto p-4 bg-white">
                              <MarkdownRenderer content={viewingResource.content || '无内容'} />
                            </div>
                          )}
                        </div>
                      </div>
                    ) : (
                      <div className="flex-1 flex items-center justify-center text-gray-400 text-sm px-4">
                        点击上方输出项查看内容
                      </div>
                    )}
                  </>
                ) : viewingResource ? (
                  <div className="flex-1 min-h-0 flex flex-col bg-gray-50/50">
                    <div className="flex items-center justify-between flex-shrink-0 px-3 py-2 border-b border-gray-100 bg-white">
                      <span className="text-sm font-medium text-gray-800 truncate">{viewingResource.name}</span>
                      {/* 单个资料内不再额外放关闭按钮，统一用右上角 X 收起 */}
                    </div>
                    <div className="flex-1 min-h-0 overflow-hidden">
                      {isEditingResource && viewingResource.type !== 'html_page' ? (
                        <textarea
                          value={editContent}
                          onChange={(e) => setEditContent(e.target.value)}
                          className="flex-1 w-full h-full p-4 text-sm text-gray-800 resize-none outline-none border-none focus:ring-0 leading-relaxed bg-white"
                          placeholder="请输入文档内容..."
                        />
                      ) : viewingResource.type === 'html_page' ? (
                        <iframe
                          title={viewingResource.name}
                          className="w-full h-full border-0 bg-white"
                          srcDoc={viewingResource.content || ''}
                        />
                      ) : (
                        <div className="h-full overflow-y-auto p-4 bg-white">
                          <MarkdownRenderer content={viewingResource.content || '无内容'} />
                        </div>
                      )}
                    </div>
                  </div>
                ) : (
                  <div className="flex-1 flex flex-col items-center justify-center py-10 text-center px-4">
                    {activeStudioTool ? (
                      <>
                        <div className="w-10 h-10 mb-3 flex items-center justify-center bg-gray-50 rounded-xl">
                          <FileOutput size={20} className="text-gray-300" />
                        </div>
                        <p className="text-xs font-medium text-gray-600 mb-1">
                          「{studioTools.find(t => t.id === activeStudioTool)?.label}」预览占位
                        </p>
                        <p className="text-xs text-gray-400">
                          这里将展示基于当前项目资料自动生成的 {studioTools.find(t => t.id === activeStudioTool)?.label} 内容。
                        </p>
                      </>
                    ) : (
                      <>
                        <div className="w-12 h-12 mb-3 flex items-center justify-center bg-gray-50 rounded-xl">
                          <FileText size={24} className="text-gray-300" />
                        </div>
                        <p className="text-xs font-medium text-gray-500 mb-1">暂未生成 Studio 输出</p>
                        <p className="text-xs text-gray-400">
                          在上方选择一种「摘要 / 学习指南 / 思维导图 / 报告」等格式，<br />系统将基于资料生成对应内容并展示在这里。
                        </p>
                      </>
                    )}
                  </div>
                )}
              </div>
            </div>
          )}
        </aside>
      </div>
    </div>
  )
}
