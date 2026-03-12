import { useState, useEffect } from 'react'
import { Plus, X, Star, Users, Check } from 'lucide-react'
import { cn } from '@/utils'
import { SimpleSearch } from '@/components/GlobalSearch'
import { skillApi } from '@/services/api'
import { useAppStore } from '@/stores/apiStore'

type MainTabType = 'recommend' | 'mine'
type MineSubTabType = 'all' | 'personal' | 'installed'

const categories = [
  { key: 'all', label: '全部' },
  { key: 'learn', label: '学习' },
  { key: 'write', label: '写作' },
  { key: 'image', label: '图片' },
  { key: 'slides', label: 'Slides' },
  { key: 'web', label: '网页' },
]

const mineSubTabs = [
  { key: 'all' as MineSubTabType, label: '全部' },
  { key: 'personal' as MineSubTabType, label: '个人' },
  { key: 'installed' as MineSubTabType, label: '已安装' },
]


// 创建技能弹窗
function CreateSkillModal({
  isOpen,
  onClose,
  onSubmit,
}: {
  isOpen: boolean
  onClose: () => void
  onSubmit: (data: { name: string; description: string; category: string }) => void
}) {
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [category, setCategory] = useState('write')

  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm">
      <div className="bg-white rounded-2xl w-full max-w-md shadow-xl overflow-hidden flex flex-col max-h-[90vh]">
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100">
          <h3 className="text-lg font-semibold text-gray-900">创建新技能</h3>
          <button onClick={onClose} className="p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors">
            <X size={18} />
          </button>
        </div>
        
        <div className="p-6 space-y-4 overflow-y-auto">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">技能名称</label>
            <input
              type="text"
              value={name}
              onChange={e => setName(e.target.value)}
              className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 transition-all"
              placeholder="例如：论文翻译助手"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">技能分类</label>
            <select
              value={category}
              onChange={e => setCategory(e.target.value)}
              className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 transition-all"
            >
              <option value="write">写作</option>
              <option value="learn">学习</option>
              <option value="image">图片</option>
              <option value="web">网页</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">系统设定 (Prompt)</label>
            <textarea
              value={description}
              onChange={e => setDescription(e.target.value)}
              className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 transition-all min-h-[120px] resize-none"
              placeholder="描述这个技能的系统指令，例如：你是一个专业的论文翻译助手，请你将接收到的英文翻译为中文..."
            />
          </div>
        </div>
        
        <div className="flex items-center justify-end px-6 py-4 border-t border-gray-100 bg-gray-50 gap-3 mt-auto">
          <button onClick={onClose} className="px-4 py-2 text-sm font-medium text-gray-600 hover:text-gray-900 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
            取消
          </button>
          <button 
            onClick={() => {
              if(name && description) {
                onSubmit({name, description, category});
                setName('');
                setDescription('');
              }
            }}
            disabled={!name || !description}
            className="px-4 py-2 text-sm font-medium text-white bg-primary-600 rounded-lg hover:bg-primary-700 disabled:opacity-50 transition-colors"
          >
            确认创建
          </button>
        </div>
      </div>
    </div>
  )
}

// 技能详情弹窗
function SkillDetailModal({
  skill,
  isOpen,
  onClose,
  onInstall,
  onUninstall,
}: {
  skill: any | null
  isOpen: boolean
  onClose: () => void
  onInstall: (id: string) => void
  onUninstall: (id: string) => void
}) {
  if (!isOpen || !skill) return null
  
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/30 backdrop-blur-sm" onClick={onClose} />
      <div className="relative bg-white w-full max-w-2xl max-h-[80vh] flex flex-col rounded-2xl shadow-2xl overflow-hidden">
        {/* 头部 */}
        <div className="flex items-start justify-between px-6 py-5 border-b border-gray-100">
          <div className="flex gap-4">
            <div className="w-12 h-12 bg-gray-100 rounded-xl flex items-center justify-center flex-shrink-0">
              <span className="text-2xl">{skill.icon}</span>
            </div>
            <div>
              <h2 className="text-base font-semibold text-gray-900">{skill.name}</h2>
              <p className="text-sm text-gray-500 mt-0.5">{skill.description}</p>
              <div className="flex items-center gap-3 mt-1.5 text-xs text-gray-400">
                <span className="flex items-center gap-1">
                  <Star size={12} className="text-yellow-500" />
                  {skill.rating}
                </span>
                <span className="flex items-center gap-1">
                  <Users size={12} />
                  {skill.users_count?.toLocaleString() || 0} 使用
                </span>
              </div>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <X size={18} />
          </button>
        </div>
        
        {/* 内容 */}
        <div className="flex-1 overflow-y-auto p-6">
          <div className="space-y-5">
            {/* 标签 */}
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2">标签</h3>
              <div className="flex flex-wrap gap-1.5">
                {skill.tags?.map((tag: string) => (
                  <span
                    key={tag}
                    className="px-3 py-1 bg-gray-100 text-gray-600 text-xs rounded-full"
                  >
                    {tag}
                  </span>
                ))}
              </div>
            </div>
            
            {/* 信息 */}
            <div className="grid grid-cols-2 gap-3">
              <div className="p-4 bg-gray-50 rounded-xl">
                <div className="text-xs text-gray-400 mb-0.5">作者</div>
                <div className="text-sm font-medium text-gray-800">{skill.author || '未知'}</div>
              </div>
              <div className="p-4 bg-gray-50 rounded-xl">
                <div className="text-xs text-gray-400 mb-0.5">分类</div>
                <div className="text-sm font-medium text-gray-800">{skill.category}</div>
              </div>
            </div>
          </div>
        </div>
        
        {/* 底部操作 */}
        <div className="flex items-center justify-between px-6 py-4 border-t border-gray-100">
          <div className="text-xs text-gray-400">
            {skill.is_installed ? '已安装此技能' : '安装后可在项目中使用'}
          </div>
          <div className="flex gap-2">
            <button
              onClick={onClose}
              className="px-4 py-2 text-sm border border-gray-200 text-gray-600 hover:bg-gray-50 rounded-lg transition-colors"
            >
              关闭
            </button>
            {skill.is_installed ? (
              <button
                onClick={() => { onUninstall(skill.id); onClose() }}
                className="px-4 py-2 text-sm text-red-500 border border-red-200 hover:bg-red-50 rounded-lg transition-colors"
              >
                卸载
              </button>
            ) : (
              <button
                onClick={() => { onInstall(skill.id); onClose() }}
                className="px-4 py-2 text-sm bg-gray-900 text-white hover:bg-gray-800 rounded-lg transition-colors"
              >
                安装
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default function SkillList() {
  const {
    skills,
    installedSkills,
    recommendedSkills,
    loading,
    fetchSkills,
    fetchInstalledSkills,
    fetchRecommendedSkills,
    installSkill,
    uninstallSkill,
  } = useAppStore()
  
  const [activeMainTab, setActiveMainTab] = useState<MainTabType>('recommend')
  const [activeMineSubTab, setActiveMineSubTab] = useState<MineSubTabType>('all')
  const [activeCategory, setActiveCategory] = useState('all')
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedSkill, setSelectedSkill] = useState<any | null>(null)
  const [showCreateModal, setShowCreateModal] = useState(false)

  const handleCreateSkill = async (data: any) => {
    try {
      await skillApi.create({ ...data, icon: '🌟' })
      setShowCreateModal(false)
      fetchSkills()
      fetchInstalledSkills()
    } catch (e) {
      console.error(e)
    }
  }
  
  // 初始化
  useEffect(() => {
    fetchSkills()
    fetchInstalledSkills()
    fetchRecommendedSkills(4)
  }, [])
  
  // 刷新列表
  const refreshSkills = () => {
    fetchSkills({ category: activeCategory !== 'all' ? activeCategory : undefined, search: searchQuery || undefined })
  }
  
  useEffect(() => {
    refreshSkills()
  }, [activeCategory, searchQuery])
  
  // 获取过滤后的技能
  const getFilteredSkills = () => {
    let filtered = skills
    
    if (activeMainTab === 'mine') {
      if (activeMineSubTab === 'personal') {
        filtered = filtered.filter(s => s.is_personal)
      } else if (activeMineSubTab === 'installed') {
        filtered = installedSkills
      }
    }
    
    return filtered
  }
  
  const filteredSkills = getFilteredSkills()
  const installedCount = installedSkills.length
  
  return (
    <div className="flex flex-col h-screen bg-white">
      {/* 顶部栏 */}
      <header className="flex items-center justify-between px-6 py-4 border-b border-gray-100">
        <h1 className="text-lg font-semibold text-gray-900">技能</h1>
        <button
          type="button"
          onClick={() => setShowCreateModal(true)}
          className="flex items-center gap-1.5 px-3 py-2 bg-gray-900 text-white text-sm font-medium rounded-lg hover:bg-gray-800 transition-colors"
        >
          <Plus size={15} />
          <span>新技能</span>
        </button>
      </header>
      
      {/* 主 Tab：推荐 / 我的 — pill 风格 */}
      <div className="flex items-center gap-1 px-6 pt-4 pb-3">
        <button
          onClick={() => setActiveMainTab('recommend')}
          className={cn(
            "px-4 py-1.5 text-sm font-medium rounded-full transition-all duration-200",
            activeMainTab === 'recommend'
              ? "bg-gray-900 text-white"
              : "text-gray-500 hover:text-gray-700 hover:bg-gray-100"
          )}
        >
          推荐
        </button>
        <button
          onClick={() => setActiveMainTab('mine')}
          className={cn(
            "px-4 py-1.5 text-sm font-medium rounded-full transition-all duration-200",
            activeMainTab === 'mine'
              ? "bg-gray-900 text-white"
              : "text-gray-500 hover:text-gray-700 hover:bg-gray-100"
          )}
        >
          我的
        </button>
      </div>
      
      {/* 内容区 */}
      <div className="flex-1 overflow-y-auto px-6 pb-6">
        {/* 推荐 Tab 内容 */}
        {activeMainTab === 'recommend' && (
          <>
            {/* 精选推荐 — 紧凑横排卡片 */}
            {recommendedSkills.length > 0 && (
              <div className="mb-6">
                <p className="text-xs font-medium text-gray-400 uppercase tracking-wider mb-3">精选</p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                  {recommendedSkills.map((skill) => (
                    <div
                      key={skill.id}
                      onClick={() => setSelectedSkill(skill)}
                      className="flex items-center gap-3 px-4 py-3 rounded-xl border border-gray-100 hover:border-gray-200 hover:shadow-sm cursor-pointer transition-all duration-200"
                    >
                      <div className="w-9 h-9 bg-gray-100 rounded-lg flex items-center justify-center flex-shrink-0">
                        <span className="text-lg">{skill.icon}</span>
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="text-sm font-medium text-gray-800 truncate">{skill.name}</p>
                        <p className="text-xs text-gray-400 truncate">{skill.description}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
            
            {/* 分类标签 + 搜索 */}
            <div className="flex items-center gap-2 mb-4 flex-wrap">
              {categories.map((cat) => (
                <button
                  key={cat.key}
                  onClick={() => setActiveCategory(cat.key)}
                  className={cn(
                    "px-3 py-1 text-xs font-medium rounded-full transition-all duration-200",
                    activeCategory === cat.key
                      ? "bg-gray-900 text-white"
                      : "text-gray-500 hover:text-gray-700 bg-gray-100 hover:bg-gray-200"
                  )}
                >
                  {cat.label}
                </button>
              ))}
              <div className="ml-auto">
                <SimpleSearch
                  placeholder="搜索技能..."
                  value={searchQuery}
                  onChange={setSearchQuery}
                  className="w-44"
                />
              </div>
            </div>
          </>
        )}
        
        {/* 我的 Tab 内容 */}
        {activeMainTab === 'mine' && (
          <div className="flex items-center gap-2 mb-4 flex-wrap">
            {mineSubTabs.map((tab) => (
              <button
                key={tab.key}
                onClick={() => setActiveMineSubTab(tab.key)}
                className={cn(
                  "px-3 py-1 text-xs font-medium rounded-full transition-all duration-200",
                  activeMineSubTab === tab.key
                    ? "bg-gray-900 text-white"
                    : "text-gray-500 hover:text-gray-700 bg-gray-100 hover:bg-gray-200"
                )}
              >
                {tab.label}
                {tab.key === 'installed' && installedCount > 0 && (
                  <span className="ml-1 opacity-70">({installedCount})</span>
                )}
              </button>
            ))}
            <div className="ml-auto">
              <SimpleSearch
                placeholder="搜索技能..."
                value={searchQuery}
                onChange={setSearchQuery}
                className="w-44"
              />
            </div>
          </div>
        )}
        
        {/* 技能列表 */}
        {loading ? (
          <div className="text-center py-12">
            <p className="text-sm text-gray-400">加载中...</p>
          </div>
        ) : filteredSkills.length > 0 ? (
          <div className="space-y-2">
            {filteredSkills.map((skill) => (
              <div
                key={skill.id}
                onClick={() => setSelectedSkill(skill)}
                className="flex items-center gap-3 px-4 py-3 rounded-xl border border-gray-100 hover:border-gray-200 hover:shadow-sm cursor-pointer transition-all duration-200"
              >
                {/* 图标 */}
                <div className="w-10 h-10 bg-gray-100 rounded-xl flex items-center justify-center flex-shrink-0">
                  <span className="text-xl">{skill.icon}</span>
                </div>
                
                {/* 信息 */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-0.5">
                    <h3 className="text-sm font-medium text-gray-800 truncate">{skill.name}</h3>
                    {skill.is_personal && (
                      <span className="px-2 py-0.5 bg-gray-100 text-gray-500 text-[11px] rounded-full flex-shrink-0">
                        个人
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-gray-400 line-clamp-1">{skill.description}</p>
                  <div className="flex items-center gap-3 mt-1 text-[11px] text-gray-400">
                    <span className="flex items-center gap-0.5">
                      <Star size={10} className="text-yellow-500" />
                      {skill.rating}
                    </span>
                    <span>{skill.author}</span>
                    <span>{skill.users_count?.toLocaleString() || 0} 使用</span>
                  </div>
                </div>
                
                {/* 操作按钮 */}
                <div className="flex items-center gap-2 flex-shrink-0">
                  <button
                    onClick={(e) => { e.stopPropagation(); setSelectedSkill(skill) }}
                    className="px-3 py-1.5 text-xs text-gray-500 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
                  >
                    详情
                  </button>
                  {skill.is_installed ? (
                    <button
                      onClick={(e) => { e.stopPropagation(); uninstallSkill(skill.id) }}
                      className="flex items-center gap-1 px-3 py-1.5 text-xs text-gray-400 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
                    >
                      <Check size={11} />
                      已安装
                    </button>
                  ) : (
                    <button
                      onClick={(e) => { e.stopPropagation(); installSkill(skill.id) }}
                      className="px-3 py-1.5 text-xs bg-gray-900 text-white rounded-lg hover:bg-gray-800 transition-colors"
                    >
                      安装
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-16">
            <p className="text-sm text-gray-400">
              {searchQuery ? '没有找到匹配的技能' : '暂无技能'}
            </p>
          </div>
        )}
      </div>
      
      {/* 创建技能弹窗 */}
      <CreateSkillModal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        onSubmit={handleCreateSkill}
      />
      {/* 技能详情弹窗 */}
      <SkillDetailModal
        skill={selectedSkill}
        isOpen={!!selectedSkill}
        onClose={() => setSelectedSkill(null)}
        onInstall={installSkill}
        onUninstall={uninstallSkill}
      />
    </div>
  )
}
