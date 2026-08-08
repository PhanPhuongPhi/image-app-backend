import os
import uuid
import aiofiles
from fastapi import UploadFile
from app.core.config import settings

class StorageService:
    def __init__(self):
        self.azure_conn_str = settings.AZURE_STORAGE_CONNECTION_STRING
        self.container_name = settings.AZURE_CONTAINER_NAME
        self.local_media_dir = "media"
        if not os.path.exists(self.local_media_dir):
            os.makedirs(self.local_media_dir, exist_ok=True)

    async def upload_file(self, file: UploadFile) -> str:
        """
        Uploads file to Azure Blob Storage if configured, otherwise stores locally.
        Returns the publicly accessible URL of the file.
        """
        file_ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
        unique_filename = f"{uuid.uuid4()}.{file_ext}"

        if self.azure_conn_str:
            try:
                from azure.storage.blob import BlobServiceClient
                blob_service_client = BlobServiceClient.from_connection_string(self.azure_conn_str)
                blob_client = blob_service_client.get_blob_client(
                    container=self.container_name, 
                    blob=unique_filename
                )
                content = await file.read()
                blob_client.upload_blob(content, overwrite=True)
                return blob_client.url
            except Exception as e:
                print(f"Azure Storage upload error: {e}. Falling back to local storage.")

        # Local storage fallback
        local_path = os.path.join(self.local_media_dir, unique_filename)
        async with aiofiles.open(local_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)

        return f"/media/{unique_filename}"

    async def delete_file(self, file_url: str) -> bool:
        """
        Deletes a file from Azure Blob or Local media directory.
        """
        if not file_url:
            return False
        
        if self.azure_conn_str and "blob.core.windows.net" in file_url:
            try:
                blob_name = file_url.split("/")[-1]
                from azure.storage.blob import BlobServiceClient
                blob_service_client = BlobServiceClient.from_connection_string(self.azure_conn_str)
                blob_client = blob_service_client.get_blob_client(
                    container=self.container_name,
                    blob=blob_name
                )
                blob_client.delete_blob()
                return True
            except Exception as e:
                print(f"Error deleting Azure blob: {e}")
                return False

        if file_url.startswith("/media/"):
            filename = file_url.replace("/media/", "")
            local_path = os.path.join(self.local_media_dir, filename)
            if os.path.exists(local_path):
                os.remove(local_path)
                return True

        return False

storage_service = StorageService()
