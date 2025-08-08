# Contrats API - Talawassi Platform

## Vue d'ensemble
Transformation de la plateforme éducative Talawassi de données mockées vers un backend fonctionnel complet avec base de données MongoDB.

## 1. Modèles de Données

### User (Utilisateur)
```python
{
  "id": ObjectId,
  "username": str,
  "email": str,
  "password_hash": str,
  "role": str, # "student", "teacher", "admin"
  "profile": {
    "first_name": str,
    "last_name": str,
    "avatar_url": str,
    "level": str, # "Débutant", "Intermédiaire", "Avancé"
    "bio": str
  },
  "progress": {
    "points_total": int,
    "streak": int,
    "completed_courses": int,
    "badges": [str]
  },
  "preferences": {
    "categories": [str],
    "notifications": bool
  },
  "created_at": datetime,
  "updated_at": datetime
}
```

### Channel (Chaîne/Enseignant)
```python
{
  "id": ObjectId,
  "name": str,
  "description": str,
  "avatar_url": str,
  "owner_id": ObjectId, # Reference to User
  "subscribers_count": int,
  "verified": bool,
  "category": str,
  "social_links": {
    "website": str,
    "twitter": str,
    "linkedin": str
  },
  "created_at": datetime,
  "updated_at": datetime
}
```

### Video (Vidéo)
```python
{
  "id": ObjectId,
  "title": str,
  "description": str,
  "thumbnail_url": str,
  "video_url": str, # YouTube URL or local file
  "duration": str, # "15:32"
  "channel_id": ObjectId,
  "category": str,
  "level": str, # "Débutant", "Intermédiaire", "Avancé"
  "tags": [str],
  "views_count": int,
  "rating": float, # 0.0 to 5.0
  "has_quiz": bool,
  "quiz_data": {
    "questions": [{
      "question": str,
      "options": [str],
      "correct_answer": int
    }]
  },
  "resources": [{
    "title": str,
    "type": str, # "pdf", "link", "exercise"
    "url": str
  }],
  "created_at": datetime,
  "updated_at": datetime
}
```

### UserProgress (Progression utilisateur)
```python
{
  "id": ObjectId,
  "user_id": ObjectId,
  "video_id": ObjectId,
  "progress_percentage": int, # 0-100
  "completed": bool,
  "quiz_score": int,
  "quiz_attempts": int,
  "watch_time": int, # seconds
  "last_watched_at": datetime,
  "created_at": datetime,
  "updated_at": datetime
}
```

### Category (Catégorie)
```python
{
  "id": ObjectId,
  "name": str,
  "icon": str,
  "color": str,
  "description": str,
  "video_count": int,
  "created_at": datetime
}
```

## 2. Endpoints API

### Authentication
- `POST /api/auth/register` - Inscription utilisateur
- `POST /api/auth/login` - Connexion utilisateur
- `POST /api/auth/logout` - Déconnexion
- `GET /api/auth/me` - Profil utilisateur actuel

### Videos
- `GET /api/videos` - Liste des vidéos (avec pagination, filtres)
- `GET /api/videos/{video_id}` - Détails d'une vidéo
- `POST /api/videos/{video_id}/view` - Enregistrer une vue
- `POST /api/videos/{video_id}/progress` - Mettre à jour la progression
- `GET /api/videos/{video_id}/quiz` - Récupérer le quiz
- `POST /api/videos/{video_id}/quiz/submit` - Soumettre les réponses du quiz

### Channels
- `GET /api/channels` - Liste des chaînes/enseignants
- `GET /api/channels/{channel_id}` - Détails d'une chaîne
- `POST /api/channels/{channel_id}/subscribe` - S'abonner à une chaîne
- `DELETE /api/channels/{channel_id}/subscribe` - Se désabonner

### User Progress
- `GET /api/user/progress` - Progression globale de l'utilisateur
- `GET /api/user/favorites` - Vidéos favorites
- `POST /api/user/favorites/{video_id}` - Ajouter aux favoris
- `DELETE /api/user/favorites/{video_id}` - Retirer des favoris

### Categories
- `GET /api/categories` - Liste des catégories
- `GET /api/categories/{category_name}/videos` - Vidéos par catégorie

### Search & Recommendations
- `GET /api/search?q={query}` - Recherche de vidéos/chaînes
- `GET /api/recommendations` - Recommandations personnalisées

## 3. Intégration Frontend/Backend

### Remplacement des données mockées

#### mockData.js -> API Calls
- `mockVideos` -> `GET /api/videos`
- `mockChannels` -> `GET /api/channels`
- `categories` -> `GET /api/categories`
- `userProgress` -> `GET /api/user/progress`

#### Composants à modifier
1. **App.js** - Ajouter contexte d'authentification
2. **Header.js** - Connecter recherche à API
3. **VideoGrid.js** - Remplacer données statiques par appels API
4. **VideoPlayer.js** - Intégrer APIs de progression et quiz
5. **Sidebar.js** - Données utilisateur dynamiques

#### Nouvelles fonctionnalités
1. **Authentification** - Login/Register avec JWT
2. **Suivi de progression** - Sauvegarde automatique
3. **Système de quiz** - Correction et scoring
4. **Recommandations** - Basées sur l'historique
5. **Recherche** - Recherche en temps réel

## 4. Sécurité et Validation

### JWT Authentication
- Tokens avec expiration (24h)
- Refresh tokens pour renouvellement
- Protection des routes sensibles

### Validation des données
- Validation Pydantic pour tous les endpoints
- Sanitisation des entrées utilisateur
- Limitation du taux de requêtes

### Permissions
- Rôles utilisateur (student, teacher, admin)
- Contrôle d'accès basé sur les rôles
- Validation des propriétés des ressources

## 5. Performance et Optimisation

### Caching
- Cache des vidéos populaires
- Cache des catégories et chaînes
- Invalidation intelligente du cache

### Pagination
- Limite de 20 vidéos par page
- Pagination cursor-based pour performance
- Lazy loading des données

### Base de données
- Index sur les champs de recherche fréquents
- Optimisation des requêtes MongoDB
- Aggregation pipelines pour statistiques

## 6. Migration des données

### Étapes de migration
1. Création des collections MongoDB
2. Insertion des données de base (catégories, chaînes)
3. Import des vidéos avec métadonnées
4. Configuration des utilisateurs test
5. Test des endpoints

### Données initiales à créer
- 8 catégories principales
- 4 chaînes d'enseignants vérifiées
- 20+ vidéos éducatives
- Utilisateurs test avec progressions
- Quiz pour vidéos principales

Cette architecture permet une transition fluide des données mockées vers un backend complet tout en préservant l'expérience utilisateur existante.