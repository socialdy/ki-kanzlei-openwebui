"""
title: n8n RAG Agent Pipe
author: Generated for cssfraesmaschinegmbh
version: 1.0.0
description: Connects Open WebUI to n8n RAG Agent workflow
"""

from pydantic import BaseModel, Field
import requests
import uuid
from typing import Generator, Iterator


class Pipe:
    class Valves(BaseModel):
        N8N_WEBHOOK_URL: str = Field(
            default="https://n8n.srv1215699.hstgr.cloud/webhook/e104e40e-6134-4825-a6f0-8a646d882662/chat",
            description="n8n Chat Webhook URL (from 'When chat message received' node)"
        )
        MODEL_NAME: str = Field(
            default="cssfraesmaschinegmbh RAG Agent",
            description="Display name for this model in Open WebUI"
        )
        TIMEOUT: int = Field(
            default=120,
            description="Request timeout in seconds"
        )

    def __init__(self):
        self.valves = self.Valves()
        self.session_id = str(uuid.uuid4())

    def pipes(self) -> list[dict]:
        """Return list of available models (just one in this case)"""
        return [
            {
                "id": "n8n-rag-agent",
                "name": self.valves.MODEL_NAME
            }
        ]

    def pipe(self, body: dict, __user__: dict = None) -> str | Generator | Iterator:
        """
        Process chat request and forward to n8n webhook.
        
        The n8n 'Edit Fields' node expects:
        - chatInput: The user's message
        - sessionId: Session identifier for chat memory
        """
        
        # Extract the last user message
        messages = body.get("messages", [])
        if not messages:
            return "Error: No messages provided"
        
        # Get the latest user message
        user_message = ""
        for msg in reversed(messages):
            if msg.get("role") == "user":
                user_message = msg.get("content", "")
                break
        
        if not user_message:
            return "Error: No user message found"
        
        # Use user ID for session persistence, or generate one
        session_id = __user__.get("id", self.session_id) if __user__ else self.session_id
        
        # Prepare payload for n8n webhook
        # Based on your 'Edit Fields' node configuration
        payload = {
            "chatInput": user_message,
            "sessionId": session_id
        }
        
        try:
            response = requests.post(
                self.valves.N8N_WEBHOOK_URL,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=self.valves.TIMEOUT
            )
            response.raise_for_status()
            
            # Handle response
            result = response.json()
            
            # n8n 'Respond to Webhook' returns the RAG Agent output
            # Adjust based on your actual response structure
            if isinstance(result, dict):
                # Common response formats from n8n
                return (
                    result.get("output") or 
                    result.get("text") or 
                    result.get("response") or 
                    result.get("message") or
                    str(result)
                )
            else:
                return str(result)
                
        except requests.exceptions.Timeout:
            return "Error: Request timed out. The RAG query might be taking too long."
        except requests.exceptions.RequestException as e:
            return f"Error connecting to n8n: {str(e)}"
        except Exception as e:
            return f"Error: {str(e)}"
