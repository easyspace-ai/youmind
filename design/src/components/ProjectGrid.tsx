import React from 'react';
import { MoreHorizontal, Star, Archive } from 'lucide-react';
import '../styles/ProjectGrid.css';

interface Project {
  ID: string;
  Name: string;
  Description?: string;
  Icon?: string;
  UpdatedAt?: string;
}

interface ProjectGridProps {
  projects: Project[];
}

export function ProjectGrid({ projects = [] }: ProjectGridProps) {
  return (
    <div className="project-grid">
      <div className="grid-header">
        <h2 className="grid-title">最近</h2>
        <div className="grid-filters">
          <button className="filter-btn active">活跃中</button>
          <button className="filter-btn">已归档</button>
        </div>
      </div>

      <div className="grid-cards">
        {projects.map((project, index) => (
          <div key={project.ID} className="project-card">
            <div className="card-header">
              <div className="card-icon">{project.Icon || '📁'}</div>
              <button className="card-menu">
                <MoreHorizontal size={16} />
              </button>
            </div>
            
            <div className="card-body">
              <h3 className="card-title">{project.Name}</h3>
              {project.Description && (
                <p className="card-description">{project.Description}</p>
              )}
            </div>

            <div className="card-footer">
              <span className="card-time">
                {formatTime(project.UpdatedAt)}
              </span>
              <div className="card-actions">
                <button className="action-btn" title="收藏">
                  <Star size={14} />
                </button>
                <button className="action-btn" title="归档">
                  <Archive size={14} />
                </button>
              </div>
            </div>
          </div>
        ))}

        {/* 添加新项目卡片 */}
        <div className="add-card">
          <div className="add-content">
            <div className="add-icon">+</div>
            <h3 className="card-title">新建项目</h3>
          </div>
        </div>
      </div>
    </div>
  );
}

function formatTime(dateString?: string): string {
  if (!dateString) return '';
  const date = new Date(dateString);
  const now = new Date();
  const diff = now.getTime() - date.getTime();
  const hours = Math.floor(diff / (1000 * 60 * 60));
  
  if (hours < 1) return '刚刚';
  if (hours < 24) return `${hours} 小时前`;
  const days = Math.floor(hours / 24);
  if (days < 2) return '昨天';
  return `${days} 天前`;
}
