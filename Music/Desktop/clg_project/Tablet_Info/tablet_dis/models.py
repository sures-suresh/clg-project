from django.db import models
from django.core.validators import MinLengthValidator

class Tablet(models.Model):
    # Names
    name_en = models.CharField(
        max_length=200,
        validators=[MinLengthValidator(2)],
        help_text="English name of the tablet"
    )
    name_ta = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Tamil name of the tablet"
    )

    # Benefits/Advantages
    advantages_en = models.TextField(
        help_text="Benefits and uses in English"
    )
    advantages_ta = models.TextField(
        blank=True,
        null=True,
        help_text="Benefits and uses in Tamil"
    )

    # Side effects/Disadvantages
    disadvantages_en = models.TextField(
        help_text="Side effects and precautions in English"
    )
    disadvantages_ta = models.TextField(
        blank=True,
        null=True,
        help_text="Side effects and precautions in Tamil"
    )

    # Dosage and timing
    dosage_timing_en = models.TextField(
        max_length=500,
        help_text="Dosage instructions in English"
    )
    dosage_timing_ta = models.TextField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Dosage instructions in Tamil"
    )

    # Age group
    age_group_en = models.CharField(
        max_length=100,
        help_text="Recommended age group in English"
    )
    age_group_ta = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Recommended age group in Tamil"
    )

    # 🔥 NEW FIELDS
    storage_en = models.TextField(
        blank=True,
        null=True,
        help_text="Storage instructions in English"
    )
    storage_ta = models.TextField(
        blank=True,
        null=True,
        help_text="Storage instructions in Tamil"
    )
    interactions_en = models.TextField(
        blank=True,
        null=True,
        help_text="Drug interactions in English"
    )
    interactions_ta = models.TextField(
        blank=True,
        null=True,
        help_text="Drug interactions in Tamil"
    )

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Tablet"
        verbose_name_plural = "Tablets"
        ordering = ['name_en']

    def __str__(self):
        return self.name_en

    def get_display_name(self, language='en'):
        """Get name in specified language with fallback"""
        if language == 'ta' and self.name_ta:
            return self.name_ta
        return self.name_en
