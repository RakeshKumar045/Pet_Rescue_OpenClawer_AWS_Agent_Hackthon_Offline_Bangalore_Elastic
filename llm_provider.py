import os
import json
from typing import Optional

try:
    import openai
except ImportError:
    openai = None

try:
    import boto3
except ImportError:
    boto3 = None


class LLMProvider:
    def __init__(self, model_name: Optional[str] = None):
        self.provider = os.getenv('MODEL_PROVIDER', 'openai').lower()
        self.model_name = model_name or os.getenv('MODEL_NAME', 'gpt-3.5-turbo')
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.bedrock_model_id = os.getenv('BEDROCK_MODEL_ID')
        self.aws_region = os.getenv('AWS_REGION', 'us-east-1')

        if self.provider == 'openai':
            if openai is None:
                raise ImportError('OpenAI client is required. Install with `pip install openai`.')
            if not self.api_key:
                raise ValueError('OPENAI_API_KEY must be set for OpenAI provider.')
            openai.api_key = self.api_key

        elif self.provider == 'bedrock':
            if boto3 is None:
                raise ImportError('boto3 is required for Bedrock support. Install with `pip install boto3`.')
            if not self.bedrock_model_id:
                raise ValueError('BEDROCK_MODEL_ID must be set for Bedrock provider.')
            self.client = boto3.client('bedrock-runtime', region_name=self.aws_region)

        else:
            raise ValueError(f'Unsupported MODEL_PROVIDER: {self.provider}')

    def chat(self, prompt: str, temperature: float = 0.7, max_tokens: int = 512) -> str:
        if self.provider == 'openai':
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=[{'role': 'user', 'content': prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message['content'].strip()

        if self.provider == 'bedrock':
            payload = json.dumps({'input': prompt})
            response = self.client.invoke_model(
                body=payload,
                contentType='application/json',
                modelId=self.bedrock_model_id,
            )
            body = response['body']
            if hasattr(body, 'read'):
                body = body.read().decode('utf-8')
            text = body.strip()
            try:
                parsed = json.loads(text)
            except ValueError:
                return text
            if isinstance(parsed, dict):
                if 'output' in parsed:
                    return parsed['output'].strip()
                if 'results' in parsed and parsed['results']:
                    first = parsed['results'][0]
                    return first.get('output_text', first.get('content', str(first))).strip()
            return text

        raise RuntimeError('LLM provider did not produce a response.')
