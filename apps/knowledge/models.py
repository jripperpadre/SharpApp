"""Knowledge base and document models."""
from django.conf import settings
from django.db import models

from apps.organizations.models import Organization, TimeStampedModel


class KnowledgeBase(TimeStampedModel):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="knowledge_bases")
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["organization", "name"], name="unique_org_knowledge_base")]
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Document(TimeStampedModel):
    class Status(models.TextChoices):
        UPLOADED = "uploaded", "Uploaded"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="documents")
    knowledge_base = models.ForeignKey(KnowledgeBase, on_delete=models.CASCADE, related_name="documents")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="uploaded_documents")
    title = models.CharField(max_length=255)
    source_url = models.URLField(blank=True)
    storage_key = models.CharField(max_length=500, blank=True)
    mime_type = models.CharField(max_length=120, blank=True)
    file_size_bytes = models.PositiveBigIntegerField(default=0)
    checksum = models.CharField(max_length=128, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UPLOADED)
    extracted_text = models.TextField(blank=True)

    class Meta:
        indexes = [models.Index(fields=["organization", "status"])]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class DocumentChunk(TimeStampedModel):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks")
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="document_chunks")
    chunk_index = models.PositiveIntegerField()
    content = models.TextField()
    embedding_model = models.CharField(max_length=120, blank=True)
    embedding = models.JSONField(default=list, blank=True)
    token_count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["document", "chunk_index"], name="unique_document_chunk_index")]
        indexes = [models.Index(fields=["organization", "document"])]
        ordering = ["document_id", "chunk_index"]

    def __str__(self) -> str:
        return f"{self.document} chunk {self.chunk_index}"
