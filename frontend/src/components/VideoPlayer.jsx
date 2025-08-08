import React, { useState } from 'react';
import { X, Volume2, VolumeX, Maximize, Settings, MessageCircle, BookOpen, CheckCircle } from 'lucide-react';
import { Button } from './ui/button';
import { Progress } from './ui/progress';
import { Badge } from './ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';

const VideoPlayer = ({ video, onClose }) => {
  const [isPlaying, setIsPlaying] = useState(true);
  const [isMuted, setIsMuted] = useState(false);
  const [progress, setProgress] = useState(video.progress || 0);
  const [showQuiz, setShowQuiz] = useState(false);

  // Mock quiz data
  const quizData = {
    question: "Quelle est la formule du théorème de Pythagore ?",
    options: [
      "a² + b² = c²",
      "a² - b² = c²",
      "a + b = c",
      "a × b = c²"
    ],
    correct: 0
  };

  const handleQuizAnswer = (answerIndex) => {
    if (answerIndex === quizData.correct) {
      alert("Correct ! Excellent travail ! 🎉");
    } else {
      alert("Essayez encore ! 💪");
    }
    setShowQuiz(false);
  };

  if (!video) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-95 z-50 flex items-center justify-center">
      <div className="w-full h-full max-w-7xl mx-auto flex flex-col lg:flex-row">
        {/* Video section */}
        <div className="flex-1 flex flex-col">
          {/* Video player */}
          <div className="relative flex-1 bg-black flex items-center justify-center">
            <img
              src={video.thumbnail}
              alt={video.title}
              className="max-w-full max-h-full object-contain"
            />
            
            {/* Play overlay - In real implementation, this would be a video */}
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="text-center text-white">
                <div className="w-20 h-20 bg-white bg-opacity-20 rounded-full flex items-center justify-center mb-4 mx-auto">
                  <div className="w-6 h-6 bg-white triangle-right"></div>
                </div>
                <p className="text-lg">Lecture en cours...</p>
                <p className="text-sm opacity-75 mt-2">
                  (Démonstration avec image - Vidéo réelle disponible avec intégration backend)
                </p>
              </div>
            </div>

            {/* Quiz overlay */}
            {showQuiz && (
              <div className="absolute inset-0 bg-black bg-opacity-80 flex items-center justify-center">
                <div className="bg-white dark:bg-gray-800 rounded-lg p-6 max-w-md mx-4">
                  <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-white">
                    Quiz Interactif
                  </h3>
                  <p className="text-gray-700 dark:text-gray-300 mb-4">
                    {quizData.question}
                  </p>
                  <div className="space-y-2">
                    {quizData.options.map((option, index) => (
                      <Button
                        key={index}
                        variant="outline"
                        className="w-full justify-start text-left"
                        onClick={() => handleQuizAnswer(index)}
                      >
                        {option}
                      </Button>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Video controls */}
            <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black to-transparent p-4">
              <div className="space-y-3">
                <Progress value={progress} className="h-1" />
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => setIsPlaying(!isPlaying)}
                      className="text-white hover:bg-white hover:bg-opacity-20"
                    >
                      <div className={`w-4 h-4 ${isPlaying ? 'pause-icon' : 'triangle-right'} bg-white`}></div>
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => setIsMuted(!isMuted)}
                      className="text-white hover:bg-white hover:bg-opacity-20"
                    >
                      {isMuted ? <VolumeX className="h-4 w-4" /> : <Volume2 className="h-4 w-4" />}
                    </Button>
                  </div>
                  
                  <div className="flex items-center space-x-3">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => setShowQuiz(true)}
                      className="text-white hover:bg-white hover:bg-opacity-20"
                    >
                      <BookOpen className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="text-white hover:bg-white hover:bg-opacity-20"
                    >
                      <Settings className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="text-white hover:bg-white hover:bg-opacity-20"
                    >
                      <Maximize className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Video info */}
          <div className="bg-white dark:bg-gray-900 p-4 space-y-3">
            <div className="flex items-start justify-between">
              <div className="flex-1 space-y-2">
                <h2 className="text-xl font-bold text-gray-900 dark:text-white">
                  {video.title}
                </h2>
                <div className="flex items-center space-x-4">
                  <div className="flex items-center space-x-2">
                    <img
                      src={video.channelAvatar}
                      alt={video.channelName}
                      className="w-8 h-8 rounded-full object-cover"
                    />
                    <div>
                      <div className="flex items-center space-x-1">
                        <span className="font-medium text-gray-900 dark:text-white">
                          {video.channelName}
                        </span>
                        {video.verified && (
                          <CheckCircle className="h-4 w-4 text-blue-500" />
                        )}
                      </div>
                      <div className="text-sm text-gray-500">
                        {video.views} vues • {video.uploadedAt}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <Button
                variant="ghost"
                size="sm"
                onClick={onClose}
                className="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
              >
                <X className="h-5 w-5" />
              </Button>
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="w-full lg:w-96 bg-white dark:bg-gray-900 border-l border-gray-200 dark:border-gray-800">
          <Tabs defaultValue="description" className="h-full flex flex-col">
            <TabsList className="grid w-full grid-cols-3 p-1 m-4">
              <TabsTrigger value="description">Description</TabsTrigger>
              <TabsTrigger value="comments">Discussion</TabsTrigger>
              <TabsTrigger value="resources">Ressources</TabsTrigger>
            </TabsList>
            
            <TabsContent value="description" className="flex-1 p-4 space-y-4">
              <div className="space-y-3">
                <div className="flex items-center space-x-2">
                  <Badge variant="secondary">{video.category}</Badge>
                  <Badge variant="outline">{video.level}</Badge>
                </div>
                
                <p className="text-gray-700 dark:text-gray-300 leading-relaxed">
                  {video.description}
                </p>
                
                {video.hasQuiz && (
                  <Button
                    onClick={() => setShowQuiz(true)}
                    className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white"
                  >
                    <BookOpen className="h-4 w-4 mr-2" />
                    Démarrer le Quiz Interactif
                  </Button>
                )}
              </div>
            </TabsContent>
            
            <TabsContent value="comments" className="flex-1 p-4">
              <div className="space-y-4">
                <div className="flex items-center space-x-3">
                  <MessageCircle className="h-5 w-5 text-gray-500" />
                  <span className="font-medium">Discussion en classe</span>
                </div>
                <div className="text-gray-500 text-center py-8">
                  <MessageCircle className="h-12 w-12 mx-auto mb-3 text-gray-300" />
                  <p>Rejoignez la discussion !</p>
                  <p className="text-sm mt-1">Posez vos questions et partagez vos réflexions</p>
                </div>
              </div>
            </TabsContent>
            
            <TabsContent value="resources" className="flex-1 p-4">
              <div className="space-y-4">
                <h3 className="font-semibold">Ressources pédagogiques</h3>
                <div className="space-y-2">
                  <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
                    <div className="font-medium text-sm">📚 Fiche de révision PDF</div>
                    <div className="text-xs text-gray-500 mt-1">Résumé du cours avec exercices</div>
                  </div>
                  <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
                    <div className="font-medium text-sm">🧮 Calculatrice interactive</div>
                    <div className="text-xs text-gray-500 mt-1">Outil d'aide aux calculs</div>
                  </div>
                  <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
                    <div className="font-medium text-sm">📊 Exercices pratiques</div>
                    <div className="text-xs text-gray-500 mt-1">Applications concrètes</div>
                  </div>
                </div>
              </div>
            </TabsContent>
          </Tabs>
        </div>
      </div>
      
      {/* Custom styles for play button */}
      <style jsx>{`
        .triangle-right {
          width: 0;
          height: 0;
          border-left: 12px solid currentColor;
          border-top: 8px solid transparent;
          border-bottom: 8px solid transparent;
          background: transparent !important;
          margin-left: 2px;
        }
        .pause-icon {
          background: linear-gradient(to right, currentColor 30%, transparent 30%, transparent 70%, currentColor 70%) !important;
        }
      `}</style>
    </div>
  );
};

export default VideoPlayer;