from django.conf import settings
from django.db import models
from common.models import CreatedUpdatedModel

class ParentProfile(CreatedUpdatedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='parent_profile')
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    dob = models.DateField(blank=True, null=True, verbose_name='Date of Birth')
    #gender = models.CharField(max_length=10, choices=[('male', 'Man'), ('female', 'Woman')])
    phone = models.CharField(max_length=20, blank=True, null=True) # TODO: Add phone validation

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"





class ChildProfile(CreatedUpdatedModel):
    parent = models.ForeignKey(ParentProfile, on_delete=models.CASCADE, related_name='children')
    name = models.CharField(max_length=255)
    dob = models.DateField(blank=True, null=True, verbose_name='Date of Birth')
    #gender = models.CharField(max_length=10, choices=[('male', 'Man'), ('female', 'Woman')])
    avatar = models.ImageField(upload_to='child_avatars/', blank=True, null=True)

    def __str__(self):
        return f"{self.name}, child of {self.parent.full_name}"