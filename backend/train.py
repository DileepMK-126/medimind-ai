"""
MediMind AI - QLoRA Fine-Tuning Pipeline
Fine-tune LLaMA 3 with QLoRA for medical domain adaptation
"""

import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    BitsAndBytesConfig,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import (
    LoraConfig,
    get_peft_model,
    prepare_model_for_kbit_training,
    TaskType
)
from datasets import Dataset
import json
from pathlib import Path
from typing import List, Dict, Optional
import argparse


class QLoRATrainer:
    """QLoRA Fine-Tuning for LLaMA 3"""
    
    def __init__(
        self,
        model_name: str = "meta-llama/Meta-Llama-3-8B-Instruct",
        output_dir: str = "./models/qlora_adapter",
        data_path: str = "./data/medical_dataset.jsonl"
    ):
        self.model_name = model_name
        self.output_dir = Path(output_dir)
        self.data_path = Path(data_path)
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Training hyperparameters
        self.lora_r = 16
        self.lora_alpha = 32
        self.lora_dropout = 0.1
        self.target_modules = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
        
        # Training arguments
        self.num_epochs = 3
        self.batch_size = 4
        self.gradient_accumulation_steps = 4
        self.learning_rate = 2e-4
        self.warmup_ratio = 0.03
        self.max_seq_length = 2048
        
        # Model and tokenizer
        self.model = None
        self.tokenizer = None
        
        print("QLoRA Trainer initialized")
    
    def load_model_and_tokenizer(self):
        """Load base model and tokenizer with 4-bit quantization"""
        print(f"Loading model: {self.model_name}")
        
        # Quantization configuration
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4"
        )
        
        # Load model
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            quantization_config=bnb_config,
            device_map="auto",
            trust_remote_code=True,
            torch_dtype=torch.float16
        )
        
        # Prepare model for k-bit training
        self.model = prepare_model_for_kbit_training(self.model)
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
            trust_remote_code=True
        )
        self.tokenizer.pad_token = self.tokenizer.eos_token
        self.tokenizer.padding_side = "right"
        
        print("Model and tokenizer loaded")
    
    def configure_lora(self):
        """Configure LoRA adapters"""
        print("Configuring LoRA adapters...")
        
        lora_config = LoraConfig(
            r=self.lora_r,
            lora_alpha=self.lora_alpha,
            lora_dropout=self.lora_dropout,
            target_modules=self.target_modules,
            bias="none",
            task_type=TaskType.CAUSAL_LM,
            inference_mode=False
        )
        
        self.model = get_peft_model(self.model, lora_config)
        
        # Print trainable parameters
        trainable_params = sum(p.numel() for p in self.model.parameters() if p.requires_grad)
        total_params = sum(p.numel() for p in self.model.parameters())
        
        print(f"Trainable parameters: {trainable_params:,}")
        print(f"Total parameters: {total_params:,}")
        print(f"Trainable %: {100 * trainable_params / total_params:.2f}%")
        
        print("LoRA configured")
    
    def load_dataset(self) -> Dataset:
        """Load and prepare medical dataset"""
        print(f"Loading dataset from {self.data_path}")
        
        # Require a real dataset to exist; do not generate sample data automatically
        if not self.data_path.exists():
            raise FileNotFoundError(
                f"Dataset not found at {self.data_path}. "
                "Please provide a real medical dataset at this path instead of using sample data."
            )
        
        # Load dataset
        data = []
        with open(self.data_path, 'r', encoding='utf-8') as f:
            for line in f:
                data.append(json.loads(line))
        
        # Convert to Hugging Face Dataset
        dataset = Dataset.from_list(data)
        
        print(f"Dataset loaded with {len(dataset)} examples")
        return dataset
    
    def _create_sample_dataset(self):
        """Sample dataset creation is disabled. Use a real dataset instead."""
        raise RuntimeError(
            "Sample dataset creation is disabled. Provide a real medical dataset at the configured data path."
        )
    
    def tokenize_function(self, examples):
        """Tokenize dataset examples"""
        # Format for LLaMA 3 chat
        formatted_texts = []
        
        for instruction, input_text, output in zip(
            examples["instruction"],
            examples["input"],
            examples["output"]
        ):
            # Create chat format
            messages = [
                {"role": "system", "content": "You are MediMind, a medical intelligence assistant providing accurate medical information."},
                {"role": "user", "content": f"{instruction}\n{input_text}".strip()},
                {"role": "assistant", "content": output}
            ]
            
            formatted = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=False
            )
            formatted_texts.append(formatted)
        
        # Tokenize
        tokenized = self.tokenizer(
            formatted_texts,
            truncation=True,
            max_length=self.max_seq_length,
            padding=False,
            return_tensors=None
        )
        
        return tokenized
    
    def prepare_dataset(self, dataset: Dataset) -> Dataset:
        """Prepare dataset for training"""
        print("Preparing dataset...")
        
        # Tokenize
        tokenized_dataset = dataset.map(
            self.tokenize_function,
            batched=True,
            remove_columns=dataset.column_names,
            desc="Tokenizing"
        )
        
        print("Dataset prepared")
        return tokenized_dataset
    
    def train(self):
        """Train the model with QLoRA"""
        print("🎯 Starting QLoRA fine-tuning...")
        
        # Load model and tokenizer
        self.load_model_and_tokenizer()
        
        # Configure LoRA
        self.configure_lora()
        
        # Load dataset
        dataset = self.load_dataset()
        
        # Prepare dataset
        tokenized_dataset = self.prepare_dataset(dataset)
        
        # Split into train and validation
        tokenized_dataset = tokenized_dataset.train_test_split(test_size=0.1)
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=str(self.output_dir),
            num_train_epochs=self.num_epochs,
            per_device_train_batch_size=self.batch_size,
            per_device_eval_batch_size=self.batch_size,
            gradient_accumulation_steps=self.gradient_accumulation_steps,
            learning_rate=self.learning_rate,
            warmup_ratio=self.warmup_ratio,
            logging_steps=10,
            save_steps=100,
            eval_steps=100,
            evaluation_strategy="steps",
            save_strategy="steps",
            fp16=True,
            bf16=False,
            optim="paged_adamw_32bit",
            lr_scheduler_type="cosine",
            gradient_checkpointing=True,
            gradient_checkpointing_kwargs={"use_reentrant": False},
            report_to="none",
            load_best_model_at_end=True,
            metric_for_best_model="eval_loss",
            greater_is_better=False
        )
        
        # Data collator
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False,
            pad_to_multiple_of=8
        )
        
        # Initialize trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=tokenized_dataset["train"],
            eval_dataset=tokenized_dataset["test"],
            data_collator=data_collator,
            tokenizer=self.tokenizer
        )
        
        # Train
        print("Starting training...")
        trainer.train()
        
        # Save final model
        print(f"Saving model to {self.output_dir}")
        trainer.save_model()
        
        # Save tokenizer
        self.tokenizer.save_pretrained(self.output_dir)
        
        print("Training completed successfully!")
        
        # Print training metrics
        print("\n📊 Training Metrics:")
        print(f"Final training loss: {trainer.state.log_history[-1].get('train_loss', 'N/A')}")
        print(f"Final evaluation loss: {trainer.state.log_history[-1].get('eval_loss', 'N/A')}")
        
        return trainer


def main():
    """Main training function"""
    parser = argparse.ArgumentParser(description="QLoRA Fine-Tuning for MediMind AI")
    parser.add_argument("--model", type=str, default="meta-llama/Meta-Llama-3-8B-Instruct", help="Base model name")
    parser.add_argument("--output", type=str, default="./models/qlora_adapter", help="Output directory")
    parser.add_argument("--data", type=str, default="./data/medical_dataset.jsonl", help="Dataset path")
    parser.add_argument("--epochs", type=int, default=3, help="Number of epochs")
    parser.add_argument("--batch_size", type=int, default=4, help="Batch size")
    parser.add_argument("--lr", type=float, default=2e-4, help="Learning rate")
    
    args = parser.parse_args()
    
    # Initialize trainer
    trainer = QLoRATrainer(
        model_name=args.model,
        output_dir=args.output,
        data_path=args.data
    )
    
    # Override with command line arguments
    trainer.num_epochs = args.epochs
    trainer.batch_size = args.batch_size
    trainer.learning_rate = args.lr
    
    # Train
    trainer.train()


if __name__ == "__main__":
    main()
