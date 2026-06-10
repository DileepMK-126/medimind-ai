"""
MediMind AI - GPU Monitoring and Optimization
GPU utilization monitoring for NVIDIA H200
"""

import torch
import pynvml
import time
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class GPUMetrics:
    """GPU metrics data class"""
    gpu_id: int
    name: str
    temperature: float
    utilization: float
    memory_used: float
    memory_total: float
    memory_free: float
    power_usage: float
    power_limit: float
    clock_graphics: float
    clock_memory: float
    active_processes: int = 0


class GPUMonitor:
    """GPU Monitor for NVIDIA H200"""
    
    def __init__(self):
        self.initialized = False
        self.device_count = 0
        self.metrics_history: List[GPUMetrics] = []
        self.max_history_size = 1000
        
        try:
            pynvml.nvmlInit()
            self.device_count = pynvml.nvmlDeviceGetCount()
            self.initialized = True
            print(f"GPU Monitor initialized with {self.device_count} device(s)")
        except Exception as e:
            print(f"WARNING: Failed to initialize GPU monitor: {e}")
    
    def get_device_name(self, gpu_id: int = 0) -> str:
        """Get GPU device name"""
        if not self.initialized:
            return "Unknown"
        
        try:
            handle = pynvml.nvmlDeviceGetHandleByIndex(gpu_id)
            name = pynvml.nvmlDeviceGetName(handle)
            return name.decode('utf-8') if isinstance(name, bytes) else name
        except:
            return "Unknown"
    
    def get_metrics(self, gpu_id: int = 0) -> Optional[Dict[str, Any]]:
        """Get current GPU metrics"""
        if not self.initialized:
            return None
        
        try:
            handle = pynvml.nvmlDeviceGetHandleByIndex(gpu_id)
            
            # Temperature
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            
            # Utilization
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            
            # Memory info
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            
            # Power
            try:
                power = pynvml.nvmlDeviceGetPowerUsage(handle) / 1000.0  # Convert to watts
                power_limit = pynvml.nvmlDeviceGetPowerManagementLimit(handle) / 1000.0
            except:
                power = 0.0
                power_limit = 0.0
            
            # Clock speeds
            try:
                clock_graphics = pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_GRAPHICS)
                clock_memory = pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_MEM)
            except:
                clock_graphics = 0.0
                clock_memory = 0.0

            active_processes = 0
            try:
                # Use compute or graphics running processes if supported
                processes = pynvml.nvmlDeviceGetComputeRunningProcesses(handle)
                active_processes = len(processes) if processes is not None else 0
            except Exception:
                try:
                    processes = pynvml.nvmlDeviceGetGraphicsRunningProcesses(handle)
                    active_processes = len(processes) if processes is not None else 0
                except Exception:
                    active_processes = 0
            
            metrics = GPUMetrics(
                gpu_id=gpu_id,
                name=self.get_device_name(gpu_id),
                temperature=float(temp),
                utilization=float(util.gpu),
                memory_used=float(mem_info.used) / 1024**3,  # GB
                memory_total=float(mem_info.total) / 1024**3,  # GB
                memory_free=float(mem_info.free) / 1024**3,  # GB
                power_usage=power,
                power_limit=power_limit,
                clock_graphics=float(clock_graphics),
                clock_memory=float(clock_memory),
                active_processes=active_processes
            )
            
            # Add to history
            self.metrics_history.append(metrics)
            if len(self.metrics_history) > self.max_history_size:
                self.metrics_history.pop(0)
            
            return asdict(metrics)
        
        except Exception as e:
            print(f"Error getting GPU metrics: {e}")
            return None
    
    def get_pytorch_memory_info(self) -> Dict[str, float]:
        """Get PyTorch memory info"""
        if not torch.cuda.is_available():
            return {}
        
        try:
            return {
                "allocated_gb": torch.cuda.memory_allocated(0) / 1024**3,
                "reserved_gb": torch.cuda.memory_reserved(0) / 1024**3,
                "max_allocated_gb": torch.cuda.max_memory_allocated(0) / 1024**3,
                "max_reserved_gb": torch.cuda.max_memory_reserved(0) / 1024**3
            }
        except:
            return {}
    
    def clear_cache(self):
        """Clear GPU cache"""
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            print("GPU cache cleared")
    
    def get_average_metrics(self, last_n: int = 10) -> Optional[Dict[str, float]]:
        """Get average metrics from history"""
        if len(self.metrics_history) < last_n:
            return None
        
        recent_metrics = self.metrics_history[-last_n:]
        
        return {
            "avg_temperature": sum(m.temperature for m in recent_metrics) / len(recent_metrics),
            "avg_utilization": sum(m.utilization for m in recent_metrics) / len(recent_metrics),
            "avg_memory_used": sum(m.memory_used for m in recent_metrics) / len(recent_metrics),
            "avg_power_usage": sum(m.power_usage for m in recent_metrics) / len(recent_metrics)
        }
    
    def print_metrics(self, metrics: GPUMetrics):
        """Print GPU metrics in formatted way"""
        print(f"\n{'='*60}")
        print(f"GPU: {metrics.name} (ID: {metrics.gpu_id})")
        print(f"{'='*60}")
        print(f"Temperature:        {metrics.temperature:.1f}°C")
        print(f"GPU Utilization:    {metrics.utilization:.1f}%")
        print(f"Memory Used:        {metrics.memory_used:.2f} GB / {metrics.memory_total:.2f} GB")
        print(f"Memory Free:        {metrics.memory_free:.2f} GB")
        print(f"Power Usage:        {metrics.power_usage:.1f} W / {metrics.power_limit:.1f} W")
        print(f"Graphics Clock:     {metrics.clock_graphics:.0f} MHz")
        print(f"Memory Clock:       {metrics.clock_memory:.0f} MHz")
        print(f"{'='*60}\n")
    
    def monitor_loop(self, interval: int = 5, duration: int = 60):
        """Monitor GPU for specified duration"""
        print(f"Starting GPU monitoring for {duration} seconds (interval: {interval}s)")
        
        end_time = time.time() + duration
        
        while time.time() < end_time:
            metrics = self.get_metrics()
            if metrics:
                self.print_metrics(metrics)
            
            time.sleep(interval)
        
        print("GPU monitoring completed")
    
    def cleanup(self):
        """Cleanup NVML"""
        if self.initialized:
            pynvml.nvmlShutdown()
            print("GPU Monitor shutdown")


class GPUOptimizer:
    """GPU Optimization utilities"""
    
    @staticmethod
    def enable_mixed_precision(model, use_bf16: bool = True):
        """Enable mixed precision training"""
        if use_bf16 and torch.cuda.is_bf16_supported():
            model = model.to(torch.bfloat16)
            print("BF16 mixed precision enabled")
        else:
            model = model.to(torch.float16)
            print("FP16 mixed precision enabled")
        
        return model
    
    @staticmethod
    def optimize_batch_size(model, input_size, max_batch_size: int = 32):
        """Find optimal batch size"""
        if not torch.cuda.is_available():
            return 1
        
        batch_size = 1
        while batch_size <= max_batch_size:
            try:
                # Try to allocate memory
                dummy_input = torch.randn(batch_size, *input_size).cuda()
                _ = model(dummy_input)
                del dummy_input
                torch.cuda.empty_cache()
                batch_size *= 2
            except RuntimeError as e:
                if "out of memory" in str(e):
                    batch_size //= 2
                    break
                raise
        
        optimal_batch_size = max(1, batch_size)
        print(f"Optimal batch size: {optimal_batch_size}")
        return optimal_batch_size
    
    @staticmethod
    def enable_gradient_checkpointing(model):
        """Enable gradient checkpointing for memory efficiency"""
        if hasattr(model, "gradient_checkpointing_enable"):
            model.gradient_checkpointing_enable()
            print("Gradient checkpointing enabled")
        return model
    
    @staticmethod
    def get_memory_summary():
        """Get detailed memory summary"""
        if not torch.cuda.is_available():
            return "CUDA not available"
        
        return torch.cuda.memory_summary()


def main():
    """Main function for testing GPU monitoring"""
    monitor = GPUMonitor()
    
    if monitor.initialized:
        # Get current metrics
        metrics = monitor.get_metrics()
        if metrics:
            monitor.print_metrics(metrics)
        
        # Get PyTorch memory info
        pytorch_mem = monitor.get_pytorch_memory_info()
        print(f"\nPyTorch Memory Info:")
        for key, value in pytorch_mem.items():
            print(f"  {key}: {value:.2f} GB")
        
        # Cleanup
        monitor.cleanup()


if __name__ == "__main__":
    main()
