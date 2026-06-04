"""
Logger Utility
Simple logging system for the game
"""

import os
import sys
import time
from typing import Optional
from enum import Enum


class LogLevel(Enum):
    """Log levels"""
    DEBUG = 0
    INFO = 1
    WARNING = 2
    ERROR = 3
    CRITICAL = 4


class Logger:
    """Simple logger for game debugging and monitoring"""
    
    def __init__(self, name: str, level: LogLevel = LogLevel.INFO):
        self.name = name
        self.level = level
        self.log_file = None
        self.start_time = time.time()
        
        # Create logs directory if it doesn't exist
        logs_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'logs')
        if not os.path.exists(logs_dir):
            os.makedirs(logs_dir)
        
        # Setup log file
        log_filename = f"game_{time.strftime('%Y%m%d_%H%M%S')}.log"
        log_path = os.path.join(logs_dir, log_filename)
        
        try:
            self.log_file = open(log_path, 'w', encoding='utf-8')
            self.log_file.write(f"Game log started at {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            self.log_file.write("=" * 50 + "\n")
        except OSError:
            self.log_file = None
    
    def _format_message(self, level: LogLevel, message: str) -> str:
        """Format log message"""
        timestamp = time.strftime('%H:%M:%S')
        level_name = level.name
        elapsed = time.time() - self.start_time
        
        return f"[{timestamp}] [{level_name}] [{elapsed:.2f}s] {self.name}: {message}"
    
    def _write_log(self, level: LogLevel, message: str):
        """Write log message to console and file"""
        if level.value < self.level.value:
            return
        
        formatted_message = self._format_message(level, message)
        
        # Write to console
        if level == LogLevel.DEBUG:
            print(f"\033[36m{formatted_message}\033[0m")  # Cyan
        elif level == LogLevel.INFO:
            print(f"\033[32m{formatted_message}\033[0m")  # Green
        elif level == LogLevel.WARNING:
            print(f"\033[33m{formatted_message}\033[0m")  # Yellow
        elif level == LogLevel.ERROR:
            print(f"\033[31m{formatted_message}\033[0m")  # Red
        elif level == LogLevel.CRITICAL:
            print(f"\033[35m{formatted_message}\033[0m")  # Magenta
        else:
            print(formatted_message)
        
        # Write to file
        if self.log_file:
            try:
                self.log_file.write(formatted_message + "\n")
                self.log_file.flush()
            except OSError:
                pass
    
    def debug(self, message: str):
        """Log debug message"""
        self._write_log(LogLevel.DEBUG, message)
    
    def info(self, message: str):
        """Log info message"""
        self._write_log(LogLevel.INFO, message)
    
    def warning(self, message: str):
        """Log warning message"""
        self._write_log(LogLevel.WARNING, message)
    
    def error(self, message: str):
        """Log error message"""
        self._write_log(LogLevel.ERROR, message)
    
    def critical(self, message: str):
        """Log critical message"""
        self._write_log(LogLevel.CRITICAL, message)
    
    def log_function_call(self, func_name: str, args: tuple = (), kwargs: dict = None):
        """Log function call"""
        kwargs = kwargs or {}
        args_str = ", ".join([str(arg) for arg in args])
        kwargs_str = ", ".join([f"{k}={v}" for k, v in kwargs.items()])
        
        params = []
        if args_str:
            params.append(args_str)
        if kwargs_str:
            params.append(kwargs_str)
        
        param_str = ", ".join(params)
        self.debug(f"Function call: {func_name}({param_str})")
    
    def log_performance(self, operation: str, duration: float):
        """Log performance measurement"""
        if duration > 0.1:  # Only log slow operations
            self.warning(f"Slow operation: {operation} took {duration:.3f}s")
        else:
            self.debug(f"Performance: {operation} took {duration:.3f}s")
    
    def log_memory_usage(self):
        """Log current memory usage"""
        try:
            import psutil
            process = psutil.Process()
            memory_info = process.memory_info()
            memory_mb = memory_info.rss / 1024 / 1024
            
            self.info(f"Memory usage: {memory_mb:.1f} MB")
        except ImportError:
            self.debug("psutil not available for memory monitoring")
    
    def log_fps(self, fps: float):
        """Log FPS"""
        if fps < 30:
            self.warning(f"Low FPS: {fps:.1f}")
        else:
            self.debug(f"FPS: {fps:.1f}")
    
    def log_event(self, event_type: str, data: str = ""):
        """Log game event"""
        self.info(f"Event: {event_type}" + (f" - {data}" if data else ""))
    
    def log_state_change(self, from_state: str, to_state: str):
        """Log state change"""
        self.info(f"State change: {from_state} -> {to_state}")
    
    def log_collision(self, obj1: str, obj2: str, position: tuple = None):
        """Log collision"""
        pos_str = f" at {position}" if position else ""
        self.debug(f"Collision: {obj1} <-> {obj2}{pos_str}")
    
    def log_input(self, input_type: str, details: str = ""):
        """Log input event"""
        self.debug(f"Input: {input_type}" + (f" - {details}" if details else ""))
    
    def log_audio(self, audio_type: str, name: str, details: str = ""):
        """Log audio event"""
        self.debug(f"Audio {audio_type}: {name}" + (f" - {details}" if details else ""))
    
    def log_render(self, render_type: str, details: str = ""):
        """Log render event"""
        self.debug(f"Render {render_type}" + (f" - {details}" if details else ""))
    
    def set_level(self, level: LogLevel):
        """Set log level"""
        self.level = level
        self.info(f"Log level set to {level.name}")
    
    def close(self):
        """Close log file"""
        if self.log_file:
            try:
                self.log_file.write(f"Game log ended at {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                self.log_file.close()
            except OSError:
                pass
            self.log_file = None


class PerformanceLogger:
    """Specialized logger for performance monitoring"""
    
    def __init__(self, logger: Logger):
        self.logger = logger
        self.frames = []
        self.last_frame_time = time.time()
    
    def log_frame(self):
        """Log a frame"""
        current_time = time.time()
        frame_time = current_time - self.last_frame_time
        self.last_frame_time = current_time
        
        self.frames.append(frame_time)
        
        # Keep only last 60 frames (1 second at 60 FPS)
        if len(self.frames) > 60:
            self.frames.pop(0)
        
        # Calculate FPS every 30 frames
        if len(self.frames) % 30 == 0:
            avg_frame_time = sum(self.frames) / len(self.frames)
            fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0
            self.logger.log_fps(fps)
    
    def log_operation_start(self, operation: str):
        """Start timing an operation"""
        return time.time()
    
    def log_operation_end(self, operation: str, start_time: float):
        """End timing an operation"""
        duration = time.time() - start_time
        self.logger.log_performance(operation, duration)


class DebugConsole:
    """Simple debug console for in-game debugging"""
    
    def __init__(self, logger: Logger):
        self.logger = logger
        self.enabled = False
        self.command_history = []
        self.current_command = ""
    
    def toggle(self):
        """Toggle debug console"""
        self.enabled = not self.enabled
        self.logger.info(f"Debug console {'enabled' if self.enabled else 'disabled'}")
    
    def execute_command(self, command: str):
        """Execute debug command"""
        self.command_history.append(command)
        
        parts = command.split()
        if not parts:
            return
        
        cmd = parts[0].lower()
        
        if cmd == 'help':
            self._show_help()
        elif cmd == 'fps':
            self._show_fps()
        elif cmd == 'memory':
            self.logger.log_memory_usage()
        elif cmd == 'clear':
            self._clear_history()
        elif cmd == 'level':
            if len(parts) > 1:
                self._set_log_level(parts[1])
        elif cmd == 'log':
            if len(parts) > 1:
                self.logger.info(" ".join(parts[1:]))
        else:
            self.logger.warning(f"Unknown command: {cmd}")
    
    def _show_help(self):
        """Show help commands"""
        help_text = """
Available commands:
  help - Show this help
  fps - Show current FPS
  memory - Show memory usage
  clear - Clear command history
  level <level> - Set log level (debug, info, warning, error, critical)
  log <message> - Log custom message
        """
        for line in help_text.strip().split('\n'):
            self.logger.info(line.strip())
    
    def _show_fps(self):
        """Show FPS information"""
        self.logger.info("FPS information not available in this context")
    
    def _clear_history(self):
        """Clear command history"""
        self.command_history.clear()
        self.logger.info("Command history cleared")
    
    def _set_log_level(self, level: str):
        """Set log level"""
        level_map = {
            'debug': LogLevel.DEBUG,
            'info': LogLevel.INFO,
            'warning': LogLevel.WARNING,
            'error': LogLevel.ERROR,
            'critical': LogLevel.CRITICAL
        }
        
        if level.lower() in level_map:
            self.logger.set_level(level_map[level.lower()])
        else:
            self.logger.warning(f"Invalid log level: {level}")


# Global logger instance
game_logger = Logger("Game")
