// Mock data for Talawassi educational video platform

export const mockChannels = [
  {
    id: 1,
    name: "Prof. Sarah Math",
    avatar: "https://images.unsplash.com/photo-1494790108755-2616c0763c65?w=150&h=150&fit=crop&crop=face",
    subscribers: "125K",
    description: "Mathématiques pour tous niveaux",
    verified: true,
    category: "Mathématiques"
  },
  {
    id: 2,
    name: "Physique Moderne",
    avatar: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=face",
    subscribers: "89K",
    description: "Comprendre la physique simplement",
    verified: true,
    category: "Sciences"
  },
  {
    id: 3,
    name: "Histoire Interactive",
    avatar: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=150&h=150&fit=crop&crop=face",
    subscribers: "156K",
    description: "L'histoire comme vous ne l'avez jamais vue",
    verified: true,
    category: "Histoire"
  },
  {
    id: 4,
    name: "Code Academy FR",
    avatar: "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop&crop=face",
    subscribers: "234K",
    description: "Programmation pour débutants",
    verified: true,
    category: "Informatique"
  }
];

export const mockVideos = [
  {
    id: 1,
    title: "Les Équations du Second Degré - Cours Complet",
    thumbnail: "https://images.unsplash.com/photo-1635070041078-e363dbe005cb?w=320&h=180&fit=crop",
    duration: "15:32",
    views: "45.2K",
    uploadedAt: "il y a 2 jours",
    channelId: 1,
    channelName: "Prof. Sarah Math",
    channelAvatar: "https://images.unsplash.com/photo-1494790108755-2616c0763c65?w=40&h=40&fit=crop&crop=face",
    description: "Apprenez à résoudre les équations du second degré avec cette méthode simple et efficace.",
    category: "Mathématiques",
    level: "Lycée",
    hasQuiz: true,
    progress: 0,
    rating: 4.8,
    verified: true
  },
  {
    id: 2,
    title: "Introduction à la Mécanique Quantique",
    thumbnail: "https://images.unsplash.com/photo-1635070041409-e363dbe005cb?w=320&h=180&fit=crop",
    duration: "22:15",
    views: "28.7K",
    uploadedAt: "il y a 5 jours",
    channelId: 2,
    channelName: "Physique Moderne",
    channelAvatar: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=40&h=40&fit=crop&crop=face",
    description: "Découvrez les bases fascinantes de la physique quantique.",
    category: "Sciences",
    level: "Université",
    hasQuiz: true,
    progress: 65,
    rating: 4.9,
    verified: true
  },
  {
    id: 3,
    title: "La Révolution Française Expliquée",
    thumbnail: "https://images.unsplash.com/photo-1581833971358-2c8b550f87b3?w=320&h=180&fit=crop",
    duration: "18:45",
    views: "67.1K",
    uploadedAt: "il y a 1 semaine",
    channelId: 3,
    channelName: "Histoire Interactive",
    channelAvatar: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=40&h=40&fit=crop&crop=face",
    description: "Plongez dans l'histoire de la Révolution française avec des reconstitutions interactives.",
    category: "Histoire",
    level: "Collège",
    hasQuiz: true,
    progress: 100,
    rating: 4.7,
    verified: true
  },
  {
    id: 4,
    title: "Apprendre React en 30 Minutes",
    thumbnail: "https://images.unsplash.com/photo-1633356122544-f134324a6cee?w=320&h=180&fit=crop",
    duration: "29:18",
    views: "123K",
    uploadedAt: "il y a 3 jours",
    channelId: 4,
    channelName: "Code Academy FR",
    channelAvatar: "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=40&h=40&fit=crop&crop=face",
    description: "Maîtrisez les bases de React avec ce tutoriel complet pour débutants.",
    category: "Informatique",
    level: "Débutant",
    hasQuiz: true,
    progress: 0,
    rating: 4.9,
    verified: true
  },
  {
    id: 5,
    title: "Géométrie : Théorème de Pythagore",
    thumbnail: "https://images.unsplash.com/photo-1596495578065-6e0763fa1178?w=320&h=180&fit=crop",
    duration: "12:30",
    views: "89.5K",
    uploadedAt: "il y a 4 jours",
    channelId: 1,
    channelName: "Prof. Sarah Math",
    channelAvatar: "https://images.unsplash.com/photo-1494790108755-2616c0763c65?w=40&h=40&fit=crop&crop=face",
    description: "Comprendre et appliquer le théorème de Pythagore avec des exemples concrets.",
    category: "Mathématiques",
    level: "Collège",
    hasQuiz: true,
    progress: 30,
    rating: 4.6,
    verified: true
  },
  {
    id: 6,
    title: "L'Art de la Renaissance",
    thumbnail: "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=320&h=180&fit=crop",
    duration: "25:45",
    views: "43.8K",
    uploadedAt: "il y a 6 jours",
    channelId: 3,
    channelName: "Histoire Interactive",
    channelAvatar: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=40&h=40&fit=crop&crop=face",
    description: "Explorez les chefs-d'œuvre de la Renaissance et leur impact culturel.",
    category: "Art & Culture",
    level: "Lycée",
    hasQuiz: true,
    progress: 0,
    rating: 4.8,
    verified: true
  }
];

export const categories = [
  { name: "Mathématiques", icon: "Calculator", color: "bg-blue-500" },
  { name: "Sciences", icon: "Microscope", color: "bg-green-500" },
  { name: "Histoire", icon: "BookOpen", color: "bg-amber-500" },
  { name: "Informatique", icon: "Code", color: "bg-purple-500" },
  { name: "Langues", icon: "Languages", color: "bg-red-500" },
  { name: "Art & Culture", icon: "Palette", color: "bg-pink-500" },
  { name: "Économie", icon: "TrendingUp", color: "bg-indigo-500" },
  { name: "Sport", icon: "Trophy", color: "bg-orange-500" }
];

export const userProgress = {
  level: "Intermédiaire",
  pointsTotal: 2450,
  streak: 7,
  completedCourses: 23,
  badges: [
    { name: "First Steps", icon: "Award", earned: true },
    { name: "Math Master", icon: "Calculator", earned: true },
    { name: "Quiz Champion", icon: "Trophy", earned: false },
    { name: "Week Warrior", icon: "Flame", earned: true }
  ]
};