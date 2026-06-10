"""
MediMind AI - Model Inference
LLaMA 3 Inference with QLoRA Adapters
"""

import os
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional

import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TextGenerationPipeline,
    pipeline
)
from peft import PeftModel
import json


class ModelInference:
    """Model Inference for LLaMA 3 with QLoRA adapters"""
    
    def __init__(
        self,
        model_name: str = "meta-llama/Meta-Llama-3-8B-Instruct",
        adapter_path: Optional[str] = None,
        device: str = "cuda",
        max_length: int = 2048,
        temperature: float = 0.7,
        top_p: float = 0.9,
        hf_token: Optional[str] = None,
        use_bf16: bool = False
    ):
        self.model_name = model_name
        self.adapter_path = adapter_path
        self.device = device
        self.max_length = max_length
        self.temperature = temperature
        self.top_p = top_p
        self.hf_token = hf_token
        self.use_bf16 = use_bf16
        
        # Load model and tokenizer
        self.tokenizer: Any = None
        self.model: Any = None
        self.pipeline: Any = None
        
        self._load_model()
    
    def _load_model(self):
        """Load model and tokenizer with quantization"""
        print(f"Loading model: {self.model_name}")
        
        # Determine device and quantization settings
        self.device = "cuda" if self.device == "cuda" and torch.cuda.is_available() else "cpu"
        model_dtype = torch.float16 if self.device == "cuda" else torch.float32

        bnb_config = None
        # Use 8-bit quantization for CPU to reduce memory usage, 4-bit for CUDA
        if self.device == "cuda":
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4"
            )
        else:
            # 8-bit quantization for CPU - much more memory efficient
            bnb_config = BitsAndBytesConfig(
                load_in_8bit=True,
                llm_int8_threshold=6.0,
                llm_int8_skip_modules=["lm_head"]
            )

        # Load tokenizer
        if self.hf_token:
            os.environ["HUGGINGFACEHUB_API_TOKEN"] = self.hf_token
            os.environ["HF_TOKEN"] = self.hf_token

        tokenizer_kwargs: Dict[str, Any] = {
            "trust_remote_code": True
        }

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
            **tokenizer_kwargs
        )
        self.tokenizer.pad_token = self.tokenizer.eos_token

        # Load base model with memory optimizations
        model_kwargs: Dict[str, Any] = {
            "trust_remote_code": True,
            "torch_dtype": model_dtype,
            "device_map": "cpu",
            "low_cpu_mem_usage": True,
            "offload_folder": "offload",  # Enable CPU offloading for overflow
        }
        if bnb_config is not None:
            model_kwargs["quantization_config"] = bnb_config

        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            **model_kwargs
        )
        
        # Load QLoRA adapter if available
        adapter_path = Path(self.adapter_path) if self.adapter_path else None
        if adapter_path and adapter_path.exists():
            print(f"Loading QLoRA adapter from {adapter_path}")
            self.model = PeftModel.from_pretrained(
                self.model,
                adapter_path,
                is_trainable=False
            )
            self.model = self.model.merge_and_unload()
        
        # Create generation pipeline
        pipeline_device = 0 if self.device == "cuda" else -1
        assert self.model is not None, "Model failed to initialize"
        assert self.tokenizer is not None, "Tokenizer failed to initialize"

        self.pipeline = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
            device=pipeline_device,
            torch_dtype=model_dtype
        )

        print("Model loaded successfully")
    
    def _format_prompt(
        self,
        query: str,
        context: str = "",
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """Format prompt for LLaMA 3 chat format"""
        
        # System prompt for medical assistant
        system_prompt = """You are MediMind, an advanced medical intelligence assistant. Your role is to provide accurate, evidence-based medical information while maintaining a professional and empathetic tone.

Guidelines:
- Provide clear, accurate medical information
- Always include appropriate disclaimers that you are an AI, not a doctor
- Cite sources when available
- If uncertain, recommend consulting a healthcare professional
- Use simple language when explaining complex concepts
- Be thorough but concise
- Prioritize patient safety"""

        # Build conversation history
        messages = [{"role": "system", "content": system_prompt}]
        
        if conversation_history:
            for msg in conversation_history[-5:]:  # Keep last 5 messages
                messages.append(msg)
        
        # Add context if available
        if context:
            messages.append({
                "role": "system",
                "content": f"Relevant medical context from documents:\n{context}"
            })
        
        # Add current query
        messages.append({"role": "user", "content": query})

        if hasattr(self.tokenizer, "apply_chat_template"):
            try:
                prompt = self.tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=True
                )
            except Exception:
                # Tokenizer may require a chat_template to be set; fall back to manual formatting
                prompt_parts = [system_prompt]
                if context:
                    prompt_parts.append(f"Relevant medical context from documents:\n{context}")
                if conversation_history:
                    for msg in conversation_history[-5:]:
                        role = msg.get("role", "user")
                        content = msg.get("content", "")
                        prompt_parts.append(f"{role.capitalize()}: {content}")
                prompt_parts.append(f"User: {query}")
                prompt_parts.append("Assistant:")
                prompt = "\n\n".join(prompt_parts)
        else:
            prompt_parts = [system_prompt]
            if context:
                prompt_parts.append(f"Relevant medical context from documents:\n{context}")
            if conversation_history:
                for msg in conversation_history[-5:]:
                    role = msg.get("role", "user")
                    content = msg.get("content", "")
                    prompt_parts.append(f"{role.capitalize()}: {content}")
            prompt_parts.append(f"User: {query}")
            prompt_parts.append("Assistant:")
            prompt = "\n\n".join(prompt_parts)

        return prompt
    
    def generate(
        self,
        query: str,
        context: str = "",
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """Generate response for query"""
        
        # Format prompt
        prompt = self._format_prompt(query, context, conversation_history)
        prompt = self._truncate_prompt_for_generation(prompt, self.max_length)
        
        # If using a small fallback model (gpt2), avoid long-running generation
        if "gpt2" in self.model_name.lower():
            # Prefer summarizing the context if available, otherwise return a short guidance
            if context:
                return self._heuristic_summary(context, max_chars=400)
            # If no context, provide a concise helper message
            return "Fallback model active (limited). Please ask a specific, concise medical question."

        # Generate response with the main model
        assert self.pipeline is not None, "Generation pipeline is not initialized"
        assert self.tokenizer is not None, "Tokenizer is not initialized"

        max_new = min(self.max_length, 1024)
        with torch.no_grad():
            outputs = self.pipeline(
                prompt,
                max_new_tokens=max_new,
                temperature=self.temperature,
                top_p=self.top_p,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                return_full_text=False
            )

        response = outputs[0]["generated_text"]

        return response.strip()
    
    def _truncate_prompt_for_generation(self, prompt: str, max_new_tokens: int) -> str:
        """Ensure the prompt fits within the model's maximum sequence length."""
        if self.tokenizer is None:
            return prompt

        max_model_length = getattr(self.tokenizer, "model_max_length", 1024)
        tokenized = self.tokenizer(prompt, return_tensors="pt", truncation=False)
        prompt_length = tokenized["input_ids"][0].shape[0]
        available = max_model_length - max_new_tokens - 10

        if prompt_length <= available:
            return prompt

        truncated = self.tokenizer(
            prompt,
            truncation=True,
            max_length=max(1, available),
            return_tensors="pt"
        )
        return self.tokenizer.decode(truncated["input_ids"][0], skip_special_tokens=True)

    def generate_stream(
        self,
        query: str,
        context: str = "",
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Generator[str, None, None]:
        """Generate streaming response"""
        
        # Format prompt
        prompt = self._format_prompt(query, context, conversation_history)
        prompt = self._truncate_prompt_for_generation(prompt, self.max_length)
        
        # If using gpt2 fallback, stream a short heuristic response
        if "gpt2" in self.model_name.lower():
            if context:
                text = self._heuristic_summary(context, max_chars=400)
            else:
                text = "Fallback model active (limited). Please ask a specific question."

            for ch in text:
                yield ch
            return

        # Generate a full response and stream it in smaller chunks
        response_text = self.generate(query, context=context, conversation_history=conversation_history)
        for i in range(0, len(response_text), 128):
            yield response_text[i:i + 128]

    def _truncate_text_for_generation(self, text: str, prefix: str, suffix: str, max_new_tokens: int) -> str:
        """Trim text to fit the model's input length for generation with a prompt prefix and suffix."""
        if self.tokenizer is None:
            return text

        try:
            # Get model max length, handling edge cases
            max_model_length = getattr(self.tokenizer, "model_max_length", 2048)
            
            # Convert to safe Python int if it's a tensor or numpy value
            try:
                max_model_length = int(max_model_length)
            except (ValueError, OverflowError):
                max_model_length = 2048
            
            # Cap extremely large values
            if max_model_length > 100000 or max_model_length < 128:
                max_model_length = 2048
            
            # Tokenize prefix and suffix with safe conversion
            try:
                prefix_tokens = len(self.tokenizer(prefix)["input_ids"])
            except Exception:
                prefix_tokens = len(prefix.split()) + 5
            
            try:
                suffix_tokens = len(self.tokenizer(suffix)["input_ids"])
            except Exception:
                suffix_tokens = len(suffix.split()) + 5
            
            # Calculate available length with safety bounds
            available = max_model_length - max_new_tokens - prefix_tokens - suffix_tokens - 10
            # Clamp to reasonable range [1, 2000]
            available = max(1, min(int(available), 2000))

            tokenized = self.tokenizer(
                text,
                truncation=True,
                max_length=available,
                return_tensors="pt"
            )
            return self.tokenizer.decode(tokenized["input_ids"][0], skip_special_tokens=True)
        except Exception as e:
            # Fallback: return first 2000 tokens worth of text
            print(f"[WARNING] Text truncation failed: {e}. Using fallback.")
            return text[:3000]  # Roughly 750 tokens
    
    def summarize(self, text: str, max_length: int = 500) -> str:
        """Summarize text"""
        if "gpt2" in self.model_name.lower():
            return self._heuristic_summary(text, max_chars=500)

        assert self.pipeline is not None, "Generation pipeline is not initialized"
        assert self.tokenizer is not None, "Tokenizer is not initialized"

        prefix = "Summarize the following medical text in a clear and concise manner:\n\n"
        suffix = "\n\nSummary:"
        text = self._truncate_text_for_generation(text, prefix, suffix, max_length)
        prompt = f"""{prefix}{text}{suffix}"""
        
        with torch.no_grad():
            outputs = self.pipeline(
                prompt,
                max_new_tokens=max_length,
                temperature=0.5,
                top_p=0.9,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                return_full_text=False
            )
        
        return outputs[0]["generated_text"].strip()
    
    def simplify_medical_report(self, report: str) -> Dict[str, str]:
        """Simplify medical report into understandable format"""
        assert self.pipeline is not None, "Generation pipeline is not initialized"
        assert self.tokenizer is not None, "Tokenizer is not initialized"

        if "gpt2" in self.model_name.lower():
            simple_explanation = report.strip().replace("\n", " ")[:500].strip()
            return {
                "simple_explanation": simple_explanation,
                "key_findings": "",
                "recommendations": "",
                "risk_indicators": ""
            }

        prefix = "Analyze the following medical report and provide:\n1. Simple language explanation\n2. Key findings\n3. Recommendations\n4. Risk indicators (if any)\n\nMedical Report:\n"
        suffix = "\n\nAnalysis:"
        report = self._truncate_text_for_generation(report, prefix, suffix, 1000)
        
        prompt = f"""{prefix}{report}{suffix}"""
        
        with torch.no_grad():
            outputs = self.pipeline(
                prompt,
                max_new_tokens=1000,
                temperature=0.5,
                top_p=0.9,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                return_full_text=False
            )
        
        response = outputs[0]["generated_text"].strip()
        
        # Parse response into sections
        sections = {
            "simple_explanation": "",
            "key_findings": "",
            "recommendations": "",
            "risk_indicators": ""
        }
        
        # Simple parsing - can be enhanced
        lines = response.split("\n")
        current_section = "simple_explanation"
        
        for line in lines:
            line = line.strip()
            if "simple" in line.lower() and "explanation" in line.lower():
                current_section = "simple_explanation"
            elif "key findings" in line.lower():
                current_section = "key_findings"
            elif "recommendations" in line.lower():
                current_section = "recommendations"
            elif "risk" in line.lower():
                current_section = "risk_indicators"
            elif line:
                sections[current_section] += line + " "
        
        return sections
    
    def extract_medical_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract medical entities from text"""
        
        prompt = f"""Extract the following medical entities from the text:
- Diseases/Conditions
- Symptoms
- Medications
- Lab values
- Procedures

Text:
{text}

Extracted entities (JSON format):"""
        
        assert self.pipeline is not None, "Generation pipeline is not initialized"
        assert self.tokenizer is not None, "Tokenizer is not initialized"

        with torch.no_grad():
            outputs = self.pipeline(
                prompt,
                max_new_tokens=500,
                temperature=0.3,
                top_p=0.9,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                return_full_text=False
            )
        
        response = outputs[0]["generated_text"].strip()
        
        # Try to parse as JSON
        try:
            entities = json.loads(response)
            return entities
        except:
            # Fallback to simple extraction
            return {
                "diseases": [],
                "symptoms": [],
                "medications": [],
                "lab_values": [],
                "procedures": []
            }
    
    def _heuristic_summary(self, text: str, max_chars: int = 500) -> str:
        """Create a short, rule-based summary for environments where the full model isn't available.

        This extracts common header fields (patient name, age/sex, report date) and a short
        excerpt from the body to form a concise summary suitable for the UI.
        """
        # Normalize
        s = text.replace('\r', '\n').replace('\n\n', '\n')

        # Try to extract common fields
        def find_label(label):
            import re
            m = re.search(rf"{label}\s*[:\-]\s*(.+)", s, flags=re.IGNORECASE)
            return m.group(1).strip() if m else None

        name = find_label('PATIENT NAME') or find_label('Patient Name')
        age_sex = find_label('AGE/SEX') or find_label('Age/Sex')
        reported = find_label('REPORTED') or find_label('Reported')
        accession = find_label('ACCESSION NO') or find_label('Accession No')

        # Build summary parts
        parts = []
        if name:
            parts.append(f"Patient: {name}")
        if age_sex:
            parts.append(f"{age_sex}")
        if accession:
            parts.append(f"Accession: {accession}")
        if reported:
            parts.append(f"Reported: {reported}")

        # Fallback excerpt
        body_excerpt = ' '.join([line.strip() for line in s.split('\n') if len(line.strip())>20])
        if body_excerpt:
            excerpt = (body_excerpt[: max(0, max_chars - 200)]).strip()
            if excerpt:
                parts.append(excerpt)

        summary = ' | '.join(parts)
        if len(summary) > max_chars:
            summary = summary[: max_chars - 3].rstrip() + '...'

        if not summary:
            return (text.replace('\n', ' ')[:max_chars]).strip() + '...'

        return summary
    
    def get_gpu_memory_usage(self) -> Dict[str, float]:
        """Get current GPU memory usage"""
        if torch.cuda.is_available():
            return {
                "allocated_gb": torch.cuda.memory_allocated(0) / 1024**3,
                "reserved_gb": torch.cuda.memory_reserved(0) / 1024**3,
                "max_allocated_gb": torch.cuda.max_memory_allocated(0) / 1024**3
            }
        return {"allocated_gb": 0, "reserved_gb": 0, "max_allocated_gb": 0}
