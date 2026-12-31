
from django.db import models


class Level(models.TextChoices):
     BEGINNER = 'beginner', 'Beginner'
     INTERMEDIATE = 'intermediate', 'Intermediate'
     ADVANCED = 'advanced', 'Advanced'

