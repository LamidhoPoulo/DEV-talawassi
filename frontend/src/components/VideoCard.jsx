import React from 'react';
import { Play, Clock, Eye, CheckCircle, Star, BarChart3 } from 'lucide-react';
import { Badge } from './ui/badge';
import { Button } from './ui/button';
import { Progress } from './ui/progress';

const VideoCard = ({ video, onPlay }) => {
  return (
    <div className="group bg-white dark:bg-gray-800 rounded-xl overflow-hidden shadow-sm hover:shadow-lg transition-all duration-300 cursor-pointer">
      {/* Thumbnail */}
      <div 
        className="relative aspect-video bg-gray-100 dark:bg-gray-700 overflow-hidden"
        onClick={() => onPlay(video)}
      >
        <img
          src={video.thumbnail}
          alt={video.title}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
        />
        
        {/* Play overlay */}
        <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-30 transition-all duration-300 flex items-center justify-center">
          <div className="opacity-0 group-hover:opacity-100 transition-opacity duration-300">
            <div className="bg-white bg-opacity-90 rounded-full p-3">
              <Play className="h-6 w-6 text-gray-900 fill-current" />
            </div>
          </div>
        </div>

        {/* Duration badge */}
        <Badge 
          variant="secondary" 
          className="absolute bottom-2 right-2 bg-black bg-opacity-70 text-white border-0 text-xs"
        >
          <Clock className="h-3 w-3 mr-1" />
          {video.duration}
        </Badge>

        {/* Progress bar */}
        {video.progress > 0 && (
          <div className="absolute bottom-0 left-0 right-0 bg-black bg-opacity-50">
            <Progress value={video.progress} className="h-1 bg-transparent" />
          </div>
        )}

        {/* Quiz indicator */}
        {video.hasQuiz && (
          <Badge 
            variant="secondary" 
            className="absolute top-2 left-2 bg-blue-600 text-white border-0 text-xs"
          >
            <BarChart3 className="h-3 w-3 mr-1" />
            Quiz
          </Badge>
        )}
      </div>

      {/* Content */}
      <div className="p-4 space-y-3">
        {/* Title and rating */}
        <div className="space-y-2">
          <h3 
            className="font-semibold text-gray-900 dark:text-white line-clamp-2 group-hover:text-blue-600 transition-colors cursor-pointer"
            onClick={() => onPlay(video)}
          >
            {video.title}
          </h3>
          
          <div className="flex items-center space-x-2">
            <div className="flex items-center space-x-1">
              <Star className="h-4 w-4 text-yellow-400 fill-current" />
              <span className="text-sm text-gray-600 dark:text-gray-400">
                {video.rating}
              </span>
            </div>
            
            <div className="flex items-center space-x-1 text-sm text-gray-500">
              <Eye className="h-3 w-3" />
              <span>{video.views}</span>
            </div>

            <Badge variant="outline" className="text-xs">
              {video.level}
            </Badge>
          </div>
        </div>

        {/* Channel info */}
        <div className="flex items-center space-x-3">
          <img
            src={video.channelAvatar}
            alt={video.channelName}
            className="w-8 h-8 rounded-full object-cover"
          />
          <div className="flex-1">
            <div className="flex items-center space-x-1">
              <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
                {video.channelName}
              </span>
              {video.verified && (
                <CheckCircle className="h-4 w-4 text-blue-500" />
              )}
            </div>
            <div className="text-xs text-gray-500 dark:text-gray-400">
              {video.uploadedAt}
            </div>
          </div>
        </div>

        {/* Category and description */}
        <div className="space-y-2">
          <Badge variant="secondary" className="text-xs">
            {video.category}
          </Badge>
          
          <p className="text-sm text-gray-600 dark:text-gray-400 line-clamp-2">
            {video.description}
          </p>
        </div>

        {/* Progress status */}
        {video.progress > 0 && (
          <div className="flex items-center justify-between text-xs text-gray-500">
            <span>Progression: {video.progress}%</span>
            {video.progress === 100 && (
              <Badge variant="secondary" className="text-xs bg-green-100 text-green-800">
                <CheckCircle className="h-3 w-3 mr-1" />
                Terminé
              </Badge>
            )}
          </div>
        )}

        {/* Action button */}
        <Button 
          onClick={() => onPlay(video)}
          className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white"
          size="sm"
        >
          <Play className="h-4 w-4 mr-2" />
          {video.progress > 0 ? 'Continuer' : 'Commencer'}
        </Button>
      </div>
    </div>
  );
};

export default VideoCard;