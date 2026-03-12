import React from 'react';
import { Sidebar } from './components/Sidebar';
import { ProjectGrid } from './components/ProjectGrid';
import { ActivityFeed } from './components/ActivityFeed';
import { projectAPI, type Project } from './lib/api';
import { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadProjects();
  }, []);

  async function loadProjects() {
    setLoading(true);
    const result = await projectAPI.getProjects();
    if (result.data) {
      setProjects(result.data);
    } else {
      setError(result.error || '加载失败');
    }
    setLoading(false);
  }

  return (
    <div className="app">
      <Sidebar />
      <main className="main-content">
        <div className="content-header">
          <h1 className="content-title">项目</h1>
          <div className="header-actions">
            <button className="btn-action">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="10"/>
                <polyline points="12 6 12 12 16 14"/>
              </svg>
              定时任务
            </button>
            <button className="btn-action">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                <polyline points="14 2 14 8 20 8"/>
              </svg>
              空白项目
            </button>
          </div>
        </div>

        {loading && <div className="loading">加载中...</div>}
        {error && <div className="error">{error}</div>}

        <div className="content-body">
          <ProjectGrid projects={projects} />
          <ActivityFeed />
        </div>
      </main>
    </div>
  );
}

export default App;
