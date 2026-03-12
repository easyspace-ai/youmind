import React from 'react';
import { MessageSquare, Youtube, Globe } from 'lucide-react';
import '../styles/ActivityFeed.css';

interface ActivityItem {
  id: string;
  type: 'message' | 'youtube' | 'web';
  title: string;
  description?: string;
  time: string;
  imageUrl?: string;
}

const activities: ActivityItem[] = [
  {
    id: '1',
    type: 'message',
    title: 'Question about "1"',
    time: '刚刚',
  },
  {
    id: '2',
    type: 'message',
    title: '"Skill: Rant to outline"',
    time: '10 分钟前',
  },
  {
    id: '3',
    type: 'web',
    title: '本地服务',
    description: 'http://192.168.3.35:18789/chat?session=main',
    time: '17 小时前',
  },
  {
    id: '4',
    type: 'message',
    title: 'Research Topic Clarification',
    time: '1 天前',
  },
  {
    id: '5',
    type: 'youtube',
    title: 'Introducing YouMind 0.5',
    time: '2 天前',
    imageUrl: 'https://img.youtube.com/vi/sample/maxresdefault.jpg',
  },
  {
    id: '6',
    type: 'youtube',
    title: 'YouMind Introduction',
    time: '2 天前',
    imageUrl: 'https://img.youtube.com/vi/sample/maxresdefault.jpg',
  },
];

export function ActivityFeed() {
  const getActivityIcon = (type: ActivityItem['type']) => {
    switch (type) {
      case 'message':
        return <MessageSquare size={16} />;
      case 'youtube':
        return <Youtube size={16} />;
      case 'web':
        return <Globe size={16} />;
    }
  };

  return (
    <div className="activity-feed">
      <div className="feed-header">
        <h2 className="feed-title">活动流</h2>
      </div>

      <div className="feed-items">
        {activities.map(activity => (
          <div key={activity.id} className="activity-item">
            {activity.imageUrl && (
              <div className="activity-thumbnail">
                <img src={activity.imageUrl} alt={activity.title} />
              </div>
            )}
            
            <div className="activity-content">
              <div className="activity-icon">
                {getActivityIcon(activity.type)}
              </div>
              <div className="activity-text">
                <h3 className="activity-title">{activity.title}</h3>
                {activity.description && (
                  <p className="activity-description">{activity.description}</p>
                )}
              </div>
            </div>

            <div className="activity-footer">
              <span className="activity-time">{activity.time}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
