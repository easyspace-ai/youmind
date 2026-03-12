import React from 'react';
import { Plus, Edit, Trash2, Zap, Book, MessageSquare, Search } from 'lucide-react';
import '../styles/SkillList.css';

interface Skill {
  id: string;
  name: string;
  description: string;
  icon: string;
  usageCount: number;
  isPublic: boolean;
}

interface SkillListProps {
  skills: Skill[];
  onNewSkill: () => void;
  onEditSkill: (skillId: string) => void;
  onDeleteSkill: (skillId: string) => void;
  onUseSkill: (skillId: string) => void;
}

const mockSkills: Skill[] = [
  {
    id: '1',
    name: 'Rant to outline',
    description: '将吐槽和想法整理成结构化大纲',
    icon: '📝',
    usageCount: 127,
    isPublic: true,
  },
  {
    id: '2',
    name: '深度研究',
    description: '对指定主题进行深度研究和分析',
    icon: '🔍',
    usageCount: 89,
    isPublic: true,
  },
  {
    id: '3',
    name: '对话助手',
    description: '日常对话和问题解答',
    icon: '💬',
    usageCount: 256,
    isPublic: true,
  },
  {
    id: '4',
    name: '文档总结',
    description: '快速总结长文档和文章要点',
    icon: '📄',
    usageCount: 64,
    isPublic: false,
  },
  {
    id: '5',
    name: '代码审查',
    description: '审查代码并提供改进建议',
    icon: '💻',
    usageCount: 43,
    isPublic: false,
  },
  {
    id: '6',
    name: '创意写作',
    description: '帮助创作故事、文章和文案',
    icon: '✨',
    usageCount: 78,
    isPublic: true,
  },
];

export function SkillList({ skills = mockSkills, onNewSkill, onEditSkill, onDeleteSkill, onUseSkill }: SkillListProps) {
  return (
    <div className="skill-list">
      <div className="skill-header">
        <div className="skill-header-left">
          <h2 className="skill-title">我的技能</h2>
          <span className="skill-count">{skills.length} 个技能</span>
        </div>
        <button className="btn-new-skill" onClick={onNewSkill}>
          <Plus size={18} />
          <span>新建技能</span>
        </button>
      </div>

      {/* 搜索框 */}
      <div className="skill-search">
        <Search size={16} className="search-icon" />
        <input type="text" placeholder="搜索技能..." />
      </div>

      {/* 技能分类 */}
      <div className="skill-tabs">
        <button className="skill-tab active">全部</button>
        <button className="skill-tab">公开</button>
        <button className="skill-tab">私有</button>
        <button className="skill-tab">常用</button>
      </div>

      {/* 技能列表 */}
      <div className="skills-grid">
        {skills.map(skill => (
          <div key={skill.id} className="skill-card">
            <div className="skill-card-header">
              <div className="skill-icon">{skill.icon}</div>
              {skill.isPublic ? (
                <span className="badge-public">公开</span>
              ) : (
                <span className="badge-private">私有</span>
              )}
            </div>
            
            <div className="skill-card-body">
              <h3 className="skill-name">{skill.name}</h3>
              <p className="skill-description">{skill.description}</p>
              
              <div className="skill-stats">
                <div className="stat-item">
                  <Zap size={14} />
                  <span>{skill.usageCount} 次使用</span>
                </div>
              </div>
            </div>

            <div className="skill-card-footer">
              <button 
                className="btn-use"
                onClick={() => onUseSkill(skill.id)}
              >
                使用
              </button>
              <div className="skill-actions">
                <button 
                  className="btn-action"
                  onClick={() => onEditSkill(skill.id)}
                  title="编辑"
                >
                  <Edit size={14} />
                </button>
                <button 
                  className="btn-action"
                  onClick={() => onDeleteSkill(skill.id)}
                  title="删除"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            </div>
          </div>
        ))}

        {/* 添加新技能卡片 */}
        <div className="skill-card add-skill-card" onClick={onNewSkill}>
          <div className="add-skill-content">
            <div className="add-icon">+</div>
            <h3 className="skill-name">新建技能</h3>
            <p className="skill-description">创建自定义技能</p>
          </div>
        </div>
      </div>
    </div>
  );
}
