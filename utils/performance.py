"""
Performance Utilities
Performance monitoring and optimization utilities
"""

import time
import functools
import threading
from typing import Dict, List, Callable, Any, Optional
from collections import deque
from utils.logger import Logger


class PerformanceMonitor:
    """Monitor game performance metrics"""
    
    def __init__(self, window_size: int = 60):
        self.logger = Logger("Performance")
        self.window_size = window_size
        self.fps_history = deque(maxlen=window_size)
        self.frame_times = deque(maxlen=window_size)
        self.operation_times: Dict[str, deque] = {}
        self.memory_usage = deque(maxlen=window_size)
        self.last_frame_time = time.time()
        self.frame_count = 0
        self.start_time = time.time()
    
    def start_frame(self):
        """Start frame timing"""
        self.last_frame_time = time.time()
    
    def end_frame(self):
        """End frame timing and record metrics"""
        current_time = time.time()
        frame_time = current_time - self.last_frame_time
        
        self.frame_times.append(frame_time)
        self.frame_count += 1
        
        # Calculate FPS
        fps = 1.0 / frame_time if frame_time > 0 else 0
        self.fps_history.append(fps)
        
        # Log performance warnings
        if frame_time > 0.05:  # 20 FPS threshold
            self.logger.warning(f"Slow frame: {frame_time:.3f}s ({fps:.1f} FPS)")
    
    def start_operation(self, operation: str) -> float:
        """Start timing an operation"""
        if operation not in self.operation_times:
            self.operation_times[operation] = deque(maxlen=self.window_size)
        return time.time()
    
    def end_operation(self, operation: str, start_time: float):
        """End timing an operation"""
        duration = time.time() - start_time
        if operation in self.operation_times:
            self.operation_times[operation].append(duration)
        
        # Log slow operations
        if duration > 0.01:  # 10ms threshold
            self.logger.warning(f"Slow operation: {operation} took {duration:.3f}s")
    
    def record_memory_usage(self):
        """Record memory usage"""
        try:
            import psutil
            process = psutil.Process()
            memory_mb = process.memory_info().rss / 1024 / 1024
            self.memory_usage.append(memory_mb)
        except ImportError:
            pass
    
    def get_average_fps(self) -> float:
        """Get average FPS"""
        if not self.fps_history:
            return 0.0
        return sum(self.fps_history) / len(self.fps_history)
    
    def get_average_frame_time(self) -> float:
        """Get average frame time"""
        if not self.frame_times:
            return 0.0
        return sum(self.frame_times) / len(self.frame_times)
    
    def get_operation_average(self, operation: str) -> float:
        """Get average time for an operation"""
        if operation not in self.operation_times or not self.operation_times[operation]:
            return 0.0
        return sum(self.operation_times[operation]) / len(self.operation_times[operation])
    
    def get_memory_average(self) -> float:
        """Get average memory usage in MB"""
        if not self.memory_usage:
            return 0.0
        return sum(self.memory_usage) / len(self.memory_usage)
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get comprehensive performance report"""
        runtime = time.time() - self.start_time
        
        report = {
            'runtime_seconds': runtime,
            'total_frames': self.frame_count,
            'average_fps': self.get_average_fps(),
            'average_frame_time': self.get_average_frame_time(),
            'average_memory_mb': self.get_memory_average(),
            'operations': {}
        }
        
        for operation, times in self.operation_times.items():
            if times:
                report['operations'][operation] = {
                    'average_time': sum(times) / len(times),
                    'max_time': max(times),
                    'min_time': min(times),
                    'call_count': len(times)
                }
        
        return report
    
    def log_performance_report(self):
        """Log performance report"""
        report = self.get_performance_report()
        
        self.logger.info("=== Performance Report ===")
        self.logger.info(f"Runtime: {report['runtime_seconds']:.1f}s")
        self.logger.info(f"Total frames: {report['total_frames']}")
        self.logger.info(f"Average FPS: {report['average_fps']:.1f}")
        self.logger.info(f"Average frame time: {report['average_frame_time']:.3f}s")
        self.logger.info(f"Average memory: {report['average_memory_mb']:.1f} MB")
        
        self.logger.info("Operations:")
        for operation, stats in report['operations'].items():
            self.logger.info(f"  {operation}: {stats['average_time']:.3f}s avg "
                           f"({stats['call_count']} calls)")
    
    def reset(self):
        """Reset all metrics"""
        self.fps_history.clear()
        self.frame_times.clear()
        self.operation_times.clear()
        self.memory_usage.clear()
        self.frame_count = 0
        self.start_time = time.time()
        self.logger.info("Performance metrics reset")


class Profiler:
    """Simple profiler for function timing"""
    
    def __init__(self):
        self.logger = Logger("Profiler")
        self.function_times: Dict[str, List[float]] = {}
        self.call_counts: Dict[str, int] = {}
    
    def profile_function(self, func_name: str, duration: float):
        """Record function execution time"""
        if func_name not in self.function_times:
            self.function_times[func_name] = []
            self.call_counts[func_name] = 0
        
        self.function_times[func_name].append(duration)
        self.call_counts[func_name] += 1
    
    def get_function_stats(self, func_name: str) -> Optional[Dict[str, float]]:
        """Get statistics for a function"""
        if func_name not in self.function_times:
            return None
        
        times = self.function_times[func_name]
        return {
            'total_time': sum(times),
            'average_time': sum(times) / len(times),
            'max_time': max(times),
            'min_time': min(times),
            'call_count': self.call_counts[func_name]
        }
    
    def get_all_stats(self) -> Dict[str, Dict[str, float]]:
        """Get statistics for all functions"""
        stats = {}
        for func_name in self.function_times:
            stats[func_name] = self.get_function_stats(func_name)
        return stats
    
    def log_stats(self):
        """Log all profiling statistics"""
        stats = self.get_all_stats()
        
        self.logger.info("=== Profiling Statistics ===")
        for func_name, func_stats in stats.items():
            self.logger.info(f"{func_name}: {func_stats['average_time']:.3f}s avg "
                           f"({func_stats['call_count']} calls)")
    
    def reset(self):
        """Reset profiling data"""
        self.function_times.clear()
        self.call_counts.clear()
        self.logger.info("Profiler reset")


def profile(profiler: Profiler = None):
    """Decorator to profile functions"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            
            if profiler:
                profiler.profile_function(func.__name__, duration)
            
            return result
        return wrapper
    return decorator


def performance_monitor(monitor: PerformanceMonitor = None):
    """Decorator to monitor function performance"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if monitor:
                start_time = monitor.start_operation(func.__name__)
                result = func(*args, **kwargs)
                monitor.end_operation(func.__name__, start_time)
                return result
            else:
                return func(*args, **kwargs)
        return wrapper
    return decorator


class FrameRateLimiter:
    """Frame rate limiter to maintain consistent FPS"""
    
    def __init__(self, target_fps: int = 60):
        self.target_fps = target_fps
        self.target_frame_time = 1.0 / target_fps
        self.last_frame_time = time.time()
    
    def wait_for_next_frame(self):
        """Wait until next frame time"""
        current_time = time.time()
        elapsed = current_time - self.last_frame_time
        
        if elapsed < self.target_frame_time:
            sleep_time = self.target_frame_time - elapsed
            time.sleep(sleep_time)
        
        self.last_frame_time = time.time()
    
    def set_target_fps(self, fps: int):
        """Set target FPS"""
        self.target_fps = fps
        self.target_frame_time = 1.0 / fps


class MemoryPool:
    """Memory pool for efficient object allocation"""
    
    def __init__(self, create_func: Callable, reset_func: Callable = None, 
                 initial_size: int = 10, max_size: int = 100):
        self.create_func = create_func
        self.reset_func = reset_func
        self.initial_size = initial_size
        self.max_size = max_size
        self.pool = []
        self.active_objects = set()
        
        # Pre-allocate initial objects
        for _ in range(initial_size):
            self.pool.append(create_func())
    
    def acquire(self) -> Any:
        """Acquire an object from the pool"""
        if self.pool:
            obj = self.pool.pop()
        else:
            obj = self.create_func()
        
        self.active_objects.add(obj)
        return obj
    
    def release(self, obj: Any):
        """Release an object back to the pool"""
        if obj in self.active_objects:
            self.active_objects.remove(obj)
            
            if self.reset_func:
                self.reset_func(obj)
            
            if len(self.pool) < self.max_size:
                self.pool.append(obj)
    
    def clear(self):
        """Clear all objects"""
        self.pool.clear()
        self.active_objects.clear()
    
    def get_stats(self) -> Dict[str, int]:
        """Get pool statistics"""
        return {
            'pool_size': len(self.pool),
            'active_objects': len(self.active_objects),
            'max_size': self.max_size
        }


class AsyncTaskManager:
    """Manage asynchronous tasks for better performance"""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.tasks = []
        self.running = False
        self.executor = None
        
        try:
            from concurrent.futures import ThreadPoolExecutor
            self.executor = ThreadPoolExecutor(max_workers=max_workers)
        except ImportError:
            pass
    
    def submit_task(self, func: Callable, *args, **kwargs):
        """Submit an asynchronous task"""
        if self.executor:
            future = self.executor.submit(func, *args, **kwargs)
            self.tasks.append(future)
            return future
        else:
            # Fallback to synchronous execution
            return func(*args, **kwargs)
    
    def wait_for_tasks(self, timeout: Optional[float] = None):
        """Wait for all tasks to complete"""
        if self.executor:
            from concurrent.futures import wait
            wait(self.tasks, timeout=timeout)
        self.tasks.clear()
    
    def shutdown(self):
        """Shutdown the task manager"""
        if self.executor:
            self.executor.shutdown(wait=True)
            self.executor = None


class BatchProcessor:
    """Process operations in batches for better performance"""
    
    def __init__(self, batch_size: int = 32):
        self.batch_size = batch_size
        self.pending_items = []
    
    def add_item(self, item: Any):
        """Add item to batch"""
        self.pending_items.append(item)
        
        if len(self.pending_items) >= self.batch_size:
            self.process_batch()
    
    def process_batch(self):
        """Process current batch"""
        if not self.pending_items:
            return
        
        batch = self.pending_items[:]
        self.pending_items.clear()
        return batch
    
    def flush(self):
        """Process remaining items"""
        if self.pending_items:
            return self.process_batch()
        return []


# Global performance monitor
performance_monitor = PerformanceMonitor()
profiler = Profiler()
frame_limiter = FrameRateLimiter()
