from django.shortcuts import render, redirect ,get_object_or_404
from .forms import VideoForm
from .models import Video
import os

def video_upload(request):
    if request.method == 'POST':
        form = VideoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('video_list')
    else:
        form = VideoForm()

    return render(request, 'videos/video_upload.html', {'form': form})


def video_list(request):
    videos = Video.objects.all()
    return render(request, 'videos/video_list.html', {'videos': videos})

def delete_video(request , video_id):
    video = get_object_or_404(Video, id=video_id)
    
    if video.video_file:
        if os.path.exists(video.video_file.path):
            os.remove(video.video_file.path)  

    # Delete the object from the database
    video.delete()
    
    return redirect('video_list')
