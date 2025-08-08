import React from 'react';
import VideoCard from './VideoCard';
import { mockVideos } from '../data/mockData';

const VideoGrid = ({ onPlayVideo }) => {
  return (
    <div className="p-6">
      {/* Section header */}
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
          Recommandé pour vous
        </h2>
        <p className="text-gray-600 dark:text-gray-400">
          Découvrez les cours populaires adaptés à votre niveau
        </p>
      </div>

      {/* Video grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        {mockVideos.map((video) => (
          <VideoCard
            key={video.id}
            video={video}
            onPlay={onPlayVideo}
          />
        ))}
      </div>

      {/* Load more section */}
      <div className="mt-12 text-center">
        <button className="px-8 py-3 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-full hover:from-blue-700 hover:to-indigo-700 transition-all duration-300 font-medium">
          Charger plus de vidéos
        </button>
      </div>
    </div>
  );
};

export default VideoGrid;