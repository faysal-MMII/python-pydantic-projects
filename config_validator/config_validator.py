from pydantic import BaseModel, Field, field_validator, ValidationError
from typing import Optional, Dict
import json
from pathlib import Path

class ServerConfig(BaseModel):
    """Server configuration with validation"""
    host: str = Field(default="localhost", description="Server hostname")
    port: int = Field(default=8000, ge=1, le=65535, description="Server port (1-65535)")
    timeout: int = Field(default=30, ge=1, le=300, description="Request timeout in seconds")
    workers: int = Field(default=4, ge=1, le=32, description="Number of worker processes")
    
    @field_validator('host')
    @classmethod
    def validate_host(cls, value):
        if not value:
            raise ValueError('Host cannot be empty')
        return value

class DatabaseConfig(BaseModel):
    """Database configuration with validation"""
    url: str = Field(..., description="Database connection URL")
    max_connections: int = Field(default=10, ge=1, le=100, description="Max database connections")
    enable_logging: bool = Field(default=False, description="Enable SQL query logging")
    timeout: int = Field(default=30, ge=5, le=120, description="Connection timeout")
    
    @field_validator('url')
    @classmethod
    def validate_url(cls, value):
        valid_prefixes = ['postgresql://', 'mysql://', 'sqlite://', 'mongodb://']
        if not any(value.startswith(prefix) for prefix in valid_prefixes):
            raise ValueError(f'Database URL must start with one of: {", ".join(valid_prefixes)}')
        return value

class APIKeysConfig(BaseModel):
    """API keys configuration"""
    openai: Optional[str] = Field(default=None, description="OpenAI API key")
    stripe: Optional[str] = Field(default=None, description="Stripe API key")
    aws: Optional[str] = Field(default=None, description="AWS access key")
    
    @field_validator('openai', 'stripe', 'aws')
    @classmethod
    def validate_api_key(cls, value):
        if value and len(value) < 10:
            raise ValueError('API key must be at least 10 characters long')
        return value

class AppConfig(BaseModel):
    """Main application configuration"""
    app_name: str = Field(..., description="Application name")
    version: str = Field(default="1.0.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")
    server: ServerConfig = Field(default_factory=ServerConfig)
    database: DatabaseConfig
    api_keys: APIKeysConfig = Field(default_factory=APIKeysConfig)
    
    @field_validator('version')
    @classmethod
    def validate_version(cls, value):
        import re
        if not re.match(r'^\d+\.\d+\.\d+$', value):
            raise ValueError('Version must be in format X.Y.Z (e.g., 1.0.0)')
        return value

def load_and_validate_config(filepath: str):
    """Load and validate configuration file"""
    print(f"\n{'='*70}")
    print(f"📂 Loading config from: {filepath}")
    print('='*70)
    
    try:
        # Load JSON file
        with open(filepath, 'r') as f:
            config_data = json.load(f)
        
        print("\n✅ JSON file loaded successfully")
        
        # Validate with Pydantic
        config = AppConfig(**config_data)
        
        print("\n✅ Configuration validated successfully!")
        print("\n📋 Configuration Details:")
        print(f"  App Name: {config.app_name}")
        print(f"  Version: {config.version}")
        print(f"  Debug Mode: {config.debug}")
        print(f"\n  Server:")
        print(f"    Host: {config.server.host}")
        print(f"    Port: {config.server.port}")
        print(f"    Timeout: {config.server.timeout}s")
        print(f"    Workers: {config.server.workers}")
        print(f"\n  Database:")
        print(f"    URL: {config.database.url}")
        print(f"    Max Connections: {config.database.max_connections}")
        print(f"    Logging: {config.database.enable_logging}")
        print(f"\n  API Keys:")
        print(f"    OpenAI: {'✓' if config.api_keys.openai else '✗'}")
        print(f"    Stripe: {'✓' if config.api_keys.stripe else '✗'}")
        print(f"    AWS: {'✓' if config.api_keys.aws else '✗'}")
        
        return config
        
    except FileNotFoundError:
        print(f"\n❌ Error: File '{filepath}' not found")
        return None
    except json.JSONDecodeError as e:
        print(f"\n❌ Error: Invalid JSON format")
        print(f"  {str(e)}")
        return None
    except ValidationError as e:
        print(f"\n❌ Configuration validation failed!")
        print(f"\n  Found {len(e.errors())} error(s):")
        for error in e.errors():
            location = ' → '.join(str(loc) for loc in error['loc'])
            print(f"    • {location}: {error['msg']}")
        return None

def demonstrate_defaults():
    """Show how defaults work"""
    print(f"\n{'='*70}")
    print("📋 Demonstrating Default Values")
    print('='*70)
    
    # Minimal config (only required fields)
    minimal_config = {
        "app_name": "MinimalApp",
        "database": {
            "url": "postgresql://localhost/testdb"
        }
    }
    
    print("\n📝 Input (minimal config with only required fields):")
    print(json.dumps(minimal_config, indent=2))
    
    try:
        config = AppConfig(**minimal_config)
        
        print("\n✅ Config created with smart defaults!")
        print("\n📋 Full Configuration (with defaults applied):")
        print(config.model_dump_json(indent=2))
        
    except ValidationError as e:
        print(f"\n❌ Validation failed: {e}")

def save_validated_config(config: AppConfig, output_path: str):
    """Save validated config to file"""
    with open(output_path, 'w') as f:
        f.write(config.model_dump_json(indent=2))
    print(f"\n💾 Validated config saved to: {output_path}")

def main():
    print("\n" + "="*70)
    print("⚙️  CONFIGURATION FILE VALIDATOR - Pydantic Demo")
    print("="*70)
    
    # Test 1: Valid config
    valid_config = load_and_validate_config('config_valid.json')
    
    # Test 2: Invalid config
    load_and_validate_config('config_invalid.json')
    
    # Test 3: Demonstrate defaults
    demonstrate_defaults()
    
    # Save validated config
    if valid_config:
        save_validated_config(valid_config, 'config_validated.json')
    
    print("\n" + "="*70)
    print("✅ All tests completed!")
    print("="*70)

if __name__ == "__main__":
    main()