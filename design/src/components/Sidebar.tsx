import React, { useState } from 'react';
import { FolderOpen, Lightbulb, Plus, Search, Settings, User, ChevronRight, MoreHorizontal } from 'lucide-react';
import '../styles/Sidebar.css';

export function Sidebar() {
  const [activeTab, setActiveTab] = useState<'projects' | 'skills'>('projects');

  const projects = [
    { id: '1', name: 'One Step', icon: '📁', time: '3 小时前' },
    { id: '2', name: '吐槽变大纲', icon: '📁', time: '19 小时前' },
    { id: '3', name: '新建项目', icon: '📁', time: '19 小时前' },
    { id: '4', name: '深度研究', icon: '📁', time: '19 小时前' },
    { id: '5', name: '深度研究', icon: '📁', time: '昨天' },
    { id: '6', name: 'Chaos', icon: '📁', time: '2 天前' },
  ];

  return (
    <aside className="sidebar">
      {/* 头部 */}
      <div className="sidebar-header">
        <div className="logo">
          <div className="logo-icon">🧠</div>
          <span className="logo-text">YouMind</span>
        </div>
        <button className="btn-new-project">
          <Plus size={16} />
          新建项目
        </button>
      </div>

      {/* 搜索 */}
      <div className="search-box">
        <Search size={16} className="search-icon" />
        <input type="text" placeholder="搜索" />
      </div>

      {/* 导航 */}
      <nav className="sidebar-nav">
        <button 
          className={`nav-tab ${activeTab === 'projects' ? 'active' : ''}`}
          onClick={() => setActiveTab('projects')}
        >
          <FolderOpen size={16} />
          项目
        </button>
        <button 
          className={`nav-tab ${activeTab === 'skills' ? 'active' : ''}`}
          onClick={() => setActiveTab('skills')}
        >
          <Lightbulb size={16} />
          技能
        </button>
      </nav>

      {/* 项目列表 */}
      <div className="projects-section">
        <div className="section-title">近期项目</div>
        {projects.map(project => (
          <div key={project.id} className="project-item">
            <div className="project-icon">{project.icon}</div>
            <div className="project-info">
              <div className="project-name">{project.name}</div>
            </div>
            <div className="project-actions">
              <button className="project-action-btn">
                <MoreHorizontal size={14} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* 底部 */}
      <div className="sidebar-footer">
        {/* 插件推广 */}
        <div className="plugin-promo">
          <div className="plugin-icon">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>
              <polyline points="15 3 21 3 21 9"/>
              <line x1="10" y1="14" x2="21" y2="3"/>
            </svg>
          </div>
          <div className="plugin-info">
            <div className="plugin-title">获取浏览器插件</div>
            <div className="plugin-desc">在任何网页上提问并保存</div>
          </div>
        </div>

        {/* 升级提示 */}
        <div className="upgrade-promo">
          <div className="upgrade-info">
            <div className="upgrade-title">免费套餐</div>
            <div className="upgrade-desc">升级以解锁全部功能和更多积分</div>
          </div>
          <button className="upgrade-btn">升级</button>
        </div>

        {/* 用户信息 */}
        <div className="user-profile">
          <div className="user-avatar">L</div>
          <div className="user-info">
            <div className="user-name">储节（Leon）</div>
          </div>
          <div className="user-actions">
            <button className="user-action-btn">
              <Settings size={14} />
            </button>
          </div>
        </div>
      </div>
    </aside>
  );
}
