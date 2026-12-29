from rest_framework import viewsets, views, response
from .serializers import *
from dashboard.models import Show, Video, Playlist
from django.db.models import Exists, OuterRef
from django.shortcuts import get_object_or_404
from api.models import AppVersion


class APIRoot(views.APIView):
    """
    API de Xarxa Català\n
    Pots fer les següents consultes:\n
    `GET /api/v2/shows/`\n
    `GET /api/v2/shows/:show_id/`\n
    `GET /api/v2/shows/:show_id/playlists/`\n
    `GET /api/v2/playlists/`\n
    `GET /api/v2/playlists/:playlist_id/`\n
    `GET /api/v2/playlists/:playlist_id/videos/`\n
    `GET /api/v2/videos/`\n
    `GET /api/v2/videos/:video_id/`\n
    `GET /api/v2/app/versions/`\n

    Fent una crida GET a aquesta pàgina pots obtenir exemples de les consultes anteriors.
    """

    def get(self, request):
        data = {
            "show": [
                    {
                        "id": "int",
                        "nom": "string",
                        "description": "string",
                        "url": "string",
                        "thumbnail": "string",
                        "cover": "string",
                        "playlists": []
                    },
                ],
            "video": [
                    {
                        "id": "int",
                        "nom": "string",
                        "show_id": "int",
                        "url": "string"
                    },
                ],
            "playlist": [
                    {
                        "id": "int",
                        "nom": "string",
                        "description": "string",
                        "cover": "string",
                        "show_id": "int",
                        "app": "bool",
                        "disabled": "bool",
                        "videos": []
                    }
                ],
            "version": [
                    {
                        "id": "int",
                        "versionCode": "int",
                        "versionString": "string"
                    }
                ],
        }

        return response.Response(data)


class ShowViewSet(viewsets.ViewSet):
    queryset = Show.objects.all().order_by('id')

    def list(self, request):
        serializer = ShowSerializer(self.queryset, many=True, context={'exclude_fields': ['playlists']})
        return response.Response(serializer.data)

    def retrieve(self, request, pk=None):
        show = get_object_or_404(self.queryset, pk=pk)
        serializer = ShowSerializer(show)
        return response.Response(serializer.data)


class PlaylistViewSet(viewsets.ViewSet):
    queryset = Playlist.objects.all().order_by('id')

    def list(self, request):
        serializer = PlaylistSerializer(self.queryset, many=True, context={'exclude_fields': ['videos']})
        return response.Response(serializer.data)

    def retrieve(self, request, pk=None):
        show = get_object_or_404(self.queryset, pk=pk)
        serializer = PlaylistSerializer(show)
        return response.Response(serializer.data)


class PlaylistShowViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PlaylistSerializer

    def get_queryset(self):
        return Playlist.objects.filter(show__id=self.kwargs['show_id'])

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['exclude_fields'] = ['videos']
        return context


class VideoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Video.objects.all().order_by('id')
    serializer_class = VideoSerializer

    def get_queryset(self):
        disabled_playlists = Playlist.objects.filter(
            videos=OuterRef('pk'),
            disabled=True,
        )
        return self.queryset.annotate(
            has_disabled_playlist=Exists(disabled_playlists),
        )


class VideoPlaylistViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = VideoSerializer

    def get_playlist(self):
        if not hasattr(self, 'playlist'):
            self.playlist = get_object_or_404(Playlist, id=self.kwargs['playlist_id'])
        return self.playlist

    def get_queryset(self):
        return self.get_playlist().videos.all()

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['playlist_disabled'] = self.get_playlist().disabled
        return context


class AppVersionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AppVersion.objects.all().order_by('id')
    serializer_class = AppVersionSerializer
