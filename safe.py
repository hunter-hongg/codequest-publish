# safe_runner.py
import sys
import builtins  # 👈 关键：显式导入 builtins 模块
import signal

# === 超时处理（跨平台备用方案）===
def timeout_handler(signum, frame):
    print("Error: Time limit exceeded", file=sys.stderr)
    sys.exit(1)

# === 定义允许的内置函数 ===
SAFE_BUILTINS = {
    'abs', 'all', 'any', 'bin', 'bool', 'chr', 'dict', 'divmod', 'enumerate',
    'filter', 'float', 'format', 'frozenset', 'hash', 'hex', 'int', 'len',
    'list', 'map', 'max', 'min', 'oct', 'ord', 'pow', 'range', 'repr',
    'reversed', 'round', 'set', 'slice', 'sorted', 'str', 'sum', 'tuple',
    'type', 'zip', 'print', 'input',
}

# 构建安全的 globals 环境
safe_globals = {
    "__builtins__": {
        name: getattr(builtins, name)
        for name in SAFE_BUILTINS
        if hasattr(builtins, name)  # 安全检查
    }
}

# === 资源限制（仅 Unix-like）===
try:
    import resource
    def set_limits():
        resource.setrlimit(resource.RLIMIT_CPU, (2, 2))          # 2秒CPU
        resource.setrlimit(resource.RLIMIT_AS, (50_000_000, 50_000_000))  # ~50MB
        resource.setrlimit(resource.RLIMIT_NPROC, (0, 0))       # 禁止 fork
    set_limits()
except (ImportError, OSError):
    pass  # Windows 或权限不足时跳过

# === 设置超时信号（仅 Unix）===
try:
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(3)  # 3秒硬超时
except (AttributeError, OSError):
    pass  # Windows 无 SIGALRM，靠外部超时

# === 读取并执行用户代码 ===
if __name__ == "__main__":
    with open(sys.argv[1], 'r') as f: 
        read = f.read()
    try:
        exec(read, safe_globals)
    except Exception as e:
        print(f"Runtime Error: {e}", file=sys.stderr)
