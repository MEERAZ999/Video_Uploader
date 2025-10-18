import os
import cv2
from django.db import models
from django.conf import settings
from django.core.files.base import ContentFile

class Video(models.Model):
    title = models.CharField(max_length=100, default="Untitled Video")  # New title field
    video_file = models.FileField(upload_to='videos/')
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def __str__(self):
        return self.title  # Better representation in admin/Django shell

    def save(self, *args, **kwargs):
        # If this is a new video (no ID yet) or the video file is being updated
        if not self.pk or 'video_file' in kwargs.get('update_fields', []):
            # Clear existing thumbnail if video is being updated
            if self.pk and self.thumbnail:
                self.thumbnail.delete(save=False)
            self.thumbnail = None

        super().save(*args, **kwargs)

        # Generate thumbnail only if video_file exists and no thumbnail
        if self.video_file and not self.thumbnail:
            self.generate_thumbnail()
            super().save(update_fields=["thumbnail"])

    def generate_thumbnail(self):
        video_path = self.video_file.path
        cap = cv2.VideoCapture(video_path)
        success, frame = cap.read()

        if success:
            # Generate thumbnail path
            thumbnail_name = f"thumbnail_{os.path.basename(self.video_file.name)}.jpg"
            thumbnail_rel_path = os.path.join('thumbnails', thumbnail_name)
            
            # Full path to save
            full_path = os.path.join(settings.MEDIA_ROOT, thumbnail_rel_path)

            # Create directory if needed
            os.makedirs(os.path.dirname(full_path), exist_ok=True)

            # Save the frame as thumbnail
            cv2.imwrite(full_path, frame)

            # Save to model
            with open(full_path, "rb") as f:
                self.thumbnail.save(thumbnail_rel_path, ContentFile(f.read()), save=False)

        cap.release()
        
         