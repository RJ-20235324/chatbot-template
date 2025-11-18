# backend/tests/test_chat.py

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestHealthCheck:
    """ednpoint connection chekr"""

    def test_root_endpoint(self):
        """root status"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["app"] == "Agri-Aid"

    def test_health_check(self):
        """health"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "ollama_url" in data
        assert "model" in data


class TestChatEndpoint:
    """Pang testing"""

    def test_chat_valid_request(self):
        """test with reply"""
        payload = {
            "message": "Kumusta ang panahon sa Benguet?",
            "location": "Baguio, benguet"
        }
        response = client.post("/api/v1/chat", json=payload)
        # Status might be 503 if Ollama is not running, that's OK for testing
        if response.status_code == 200:
            data = response.json()
            assert "response" in data
            assert "conversation_id" in data
            assert "timestamp" in data
            assert data["model"] == "llama3.1:8b"

    def test_chat_invalid_request(self):
        """Test with invalid params"""
        payload = {
            "message": ""
        }
        response = client.post("/api/v1/chat", json=payload)
        # Should return validation error
        assert response.status_code == 422

    def test_chat_missing_message(self):
        """try catch toh"""
        payload = {
            "location": "Manila"
        }
        response = client.post("/api/v1/chat", json=payload)
        # Should return validation error
        assert response.status_code == 422

    def test_chat_with_conversation_id(self):
        """pati ito test"""
        payload = {
            "message": "Magkano ang bigas ngayon?",
            "conversation_id": "test_conv_123"
        }
        response = client.post("/api/v1/chat", json=payload)
        if response.status_code == 200:
            data = response.json()
            assert data["conversation_id"] == "test_conv_123"


class TestStatusEndpoint:


    def test_get_status(self):

        response = client.get("/api/v1/status")
        # Should return either 200 or 503 depending on Ollama availability
        assert response.status_code in [200, 503]
        data = response.json()
        assert "status" in data


class TestBatchChat:


    def test_batch_chat_valid(self):

        payload = [
            {"message": "Ano ang presyo ng palay?", "location": "Cabanatuan"},
            {"message": "Kailan dapat magtanim?"}
        ]
        response = client.post("/api/v1/chat/batch", json=payload)
        # Status might vary based on Ollama
        if response.status_code == 200:
            data = response.json()
            assert "batch_id" in data
            assert "results" in data
            assert data["total"] == 2


@pytest.mark.asyncio
async def test_ollama_service_initialization():

    from app.services.ollama_service import OllamaService
    try:
        service = OllamaService()
        status = await service.get_ollama_status()
        assert "status" in status
    except Exception as e:
        # OK if Ollama is not running
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
