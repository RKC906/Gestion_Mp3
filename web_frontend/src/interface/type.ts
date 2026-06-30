// Représente un morceau de musique MP3 stocké en base
export interface MP3Track {
  id: number;
  title: string;
  artist: string;
  genre: string;
  duration: number; // en secondes
  language: string;
  server_path: string;
}

// Représente la réponse de l'algorithme de génération
export interface PlaylistResponse {
  target_duration_minutes: number;
  total_duration_seconds: number;
  total_duration_formatted: string;
  tracks: MP3Track[];
}