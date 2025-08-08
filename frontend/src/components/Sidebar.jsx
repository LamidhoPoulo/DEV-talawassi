import React from 'react';
import { Home, TrendingUp, BookOpen, Users, Clock, Heart, Settings, User, Trophy, Award } from 'lucide-react';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Separator } from './ui/separator';
import { categories, mockChannels } from '../data/mockData';

const Sidebar = ({ isOpen, userProgress }) => {
  const menuItems = [
    { icon: Home, label: 'Accueil', active: true },
    { icon: TrendingUp, label: 'Tendances', count: 12 },
    { icon: BookOpen, label: 'Ma Bibliothèque' },
    { icon: Clock, label: 'Regarder plus tard', count: 5 },
    { icon: Heart, label: 'Favoris', count: 23 },
    { icon: Trophy, label: 'Mes Progrès' }
  ];

  if (!isOpen) return null;

  return (
    <aside className="fixed left-0 top-16 h-[calc(100vh-4rem)] w-64 bg-white dark:bg-gray-900 border-r border-gray-200 dark:border-gray-800 overflow-y-auto z-40">
      <div className="p-4 space-y-6">
        {/* Main Navigation */}
        <div className="space-y-1">
          {menuItems.map((item, index) => (
            <Button
              key={index}
              variant={item.active ? 'secondary' : 'ghost'}
              className="w-full justify-start space-x-3"
              size="sm"
            >
              <item.icon className="h-4 w-4" />
              <span className="flex-1 text-left">{item.label}</span>
              {item.count && (
                <Badge variant="secondary" className="ml-auto">
                  {item.count}
                </Badge>
              )}
            </Button>
          ))}
        </div>

        <Separator />

        {/* User Progress */}
        <div className="space-y-3">
          <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300">
            Mes Progrès
          </h3>
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span>Niveau: {userProgress.level}</span>
              <Badge variant="outline">{userProgress.pointsTotal} pts</Badge>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span>Série actuelle</span>
              <Badge variant="secondary" className="flex items-center space-x-1">
                <Award className="h-3 w-3" />
                <span>{userProgress.streak} jours</span>
              </Badge>
            </div>
            <div className="text-sm text-gray-600 dark:text-gray-400">
              {userProgress.completedCourses} cours terminés
            </div>
          </div>
        </div>

        <Separator />

        {/* Categories */}
        <div className="space-y-3">
          <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300">
            Matières
          </h3>
          <div className="space-y-1">
            {categories.slice(0, 6).map((category, index) => (
              <Button
                key={index}
                variant="ghost"
                className="w-full justify-start space-x-3"
                size="sm"
              >
                <div className={`w-3 h-3 rounded-full ${category.color}`} />
                <span className="flex-1 text-left">{category.name}</span>
              </Button>
            ))}
          </div>
        </div>

        <Separator />

        {/* Subscribed Channels */}
        <div className="space-y-3">
          <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300">
            Mes Enseignants
          </h3>
          <div className="space-y-2">
            {mockChannels.slice(0, 4).map((channel) => (
              <Button
                key={channel.id}
                variant="ghost"
                className="w-full justify-start space-x-3 h-auto p-2"
                size="sm"
              >
                <img
                  src={channel.avatar}
                  alt={channel.name}
                  className="w-6 h-6 rounded-full object-cover"
                />
                <div className="flex-1 text-left">
                  <div className="text-sm font-medium truncate">
                    {channel.name}
                  </div>
                  <div className="text-xs text-gray-500 dark:text-gray-400">
                    {channel.subscribers}
                  </div>
                </div>
              </Button>
            ))}
          </div>
        </div>

        <Separator />

        {/* Settings */}
        <div className="space-y-1">
          <Button variant="ghost" className="w-full justify-start space-x-3" size="sm">
            <Settings className="h-4 w-4" />
            <span>Paramètres</span>
          </Button>
          <Button variant="ghost" className="w-full justify-start space-x-3" size="sm">
            <User className="h-4 w-4" />
            <span>Mon Compte</span>
          </Button>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;