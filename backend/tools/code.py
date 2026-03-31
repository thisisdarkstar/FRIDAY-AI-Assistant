"""
Code Tools - Write, edit, and execute code
"""

import os
import sys
import logging
import subprocess
import tempfile
from typing import Dict, Any, Optional, List
from pathlib import Path

logger = logging.getLogger(__name__)

CODE_TEMPLATES = {
    "python": '''#!/usr/bin/env python3
"""
{description}
"""

def main():
    pass

if __name__ == "__main__":
    main()
''',
    "javascript": '''// {description}

function main() {{
    
}}

main();
''',
    "html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
</head>
<body>
    
</body>
</html>
''',
    "css": '''/* {description} */

body {{
    
}}
''',
    "batch": '''@echo off
REM {description}

''',
    "powershell": '''# {description}

''',
    "json": '''{{
    "description": "{description}"
}}
''',
    "xml": '''<?xml version="1.0" encoding="UTF-8"?>
<!-- {description} -->
<root>
    
</root>
'''
}


class CodeTool:
    """Code generation and execution."""
    
    @staticmethod
    def create_file(filename: str, content: str = None, template: str = None, description: str = "") -> Dict[str, Any]:
        """Create a code file."""
        try:
            if template and template in CODE_TEMPLATES:
                content = CODE_TEMPLATES[template].format(
                    description=description or "Generated code",
                    title=description or "New Page"
                )
            
            if not content:
                content = CODE_TEMPLATES.get("python", "").format(description=description or "Generated code")
            
            # Determine directory
            save_dir = Path(os.path.expanduser("~/Desktop/Friday_Code"))
            save_dir.mkdir(parents=True, exist_ok=True)
            
            # Add extension if needed
            if "." not in filename:
                ext_map = {
                    "python": ".py",
                    "javascript": ".js",
                    "html": ".html",
                    "css": ".css",
                    "batch": ".bat",
                    "powershell": ".ps1",
                    "json": ".json",
                    "xml": ".xml"
                }
                filename = filename + ext_map.get(template, ".py")
            
            filepath = save_dir / filename
            filepath.write_text(content, encoding="utf-8")
            
            return {
                "success": True,
                "path": str(filepath),
                "filename": filename,
                "content": content
            }
        except Exception as e:
            logger.error(f"Create file error: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def execute_code(code: str, language: str = "python") -> Dict[str, Any]:
        """Execute code and return output."""
        try:
            if language.lower() in ["python", "py"]:
                return CodeTool._run_python(code)
            elif language.lower() in ["javascript", "js"]:
                return CodeTool._run_javascript(code)
            elif language.lower() in ["batch", "bat", "cmd"]:
                return CodeTool._run_batch(code)
            elif language.lower() in ["powershell", "ps1"]:
                return CodeTool._run_powershell(code)
            else:
                return {"success": False, "error": f"Unsupported language: {language}"}
        except Exception as e:
            logger.error(f"Execute code error: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def _run_python(code: str) -> Dict[str, Any]:
        """Run Python code."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(code)
            temp_file = f.name
        
        try:
            result = subprocess.run(
                [sys.executable, temp_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            return {
                "success": True,
                "output": result.stdout,
                "error": result.stderr if result.stderr else None,
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Execution timed out (30s)"}
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            try:
                os.remove(temp_file)
            except:
                pass
    
    @staticmethod
    def _run_javascript(code: str) -> Dict[str, Any]:
        """Run JavaScript code."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(code)
            temp_file = f.name
        
        try:
            result = subprocess.run(
                ["node", temp_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            return {
                "success": True,
                "output": result.stdout,
                "error": result.stderr if result.stderr else None,
                "returncode": result.returncode
            }
        except FileNotFoundError:
            return {"success": False, "error": "Node.js not installed"}
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Execution timed out"}
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            try:
                os.remove(temp_file)
            except:
                pass
    
    @staticmethod
    def _run_batch(code: str) -> Dict[str, Any]:
        """Run batch file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".bat", delete=False, encoding="utf-8") as f:
            f.write(code)
            temp_file = f.name
        
        try:
            result = subprocess.run(
                [temp_file],
                capture_output=True,
                text=True,
                timeout=30,
                shell=True
            )
            return {
                "success": True,
                "output": result.stdout,
                "error": result.stderr if result.stderr else None,
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Execution timed out"}
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            try:
                os.remove(temp_file)
            except:
                pass
    
    @staticmethod
    def _run_powershell(code: str) -> Dict[str, Any]:
        """Run PowerShell script."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".ps1", delete=False, encoding="utf-8") as f:
            f.write(code)
            temp_file = f.name
        
        try:
            result = subprocess.run(
                ["powershell", "-ExecutionPolicy", "Bypass", "-File", temp_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            return {
                "success": True,
                "output": result.stdout,
                "error": result.stderr if result.stderr else None,
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Execution timed out"}
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            try:
                os.remove(temp_file)
            except:
                pass
    
    @staticmethod
    def get_supported_languages() -> List[str]:
        """Get list of supported languages."""
        return ["python", "javascript", "batch", "powershell"]


# Public API
def create_code_file(filename: str, content: str = None, template: str = None, description: str = "") -> Dict[str, Any]:
    return CodeTool.create_file(filename, content, template, description)

def execute_code(code: str, language: str = "python") -> Dict[str, Any]:
    return CodeTool.execute_code(code, language)

def run_python(code: str) -> Dict[str, Any]:
    return CodeTool._run_python(code)

def get_supported_languages() -> List[str]:
    return CodeTool.get_supported_languages()
