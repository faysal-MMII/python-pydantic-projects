from pydantic import BaseModel, EmailStr, field_validator, ValidationError
from typing import Optional
import csv
from pathlib import Path

class EmployeeRecord(BaseModel):
    """Employee record with validation"""
    name: str
    email: EmailStr
    age: int
    salary: float
    country: str
    phone: Optional[str] = None
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, value):
        if not value or not value.strip():
            raise ValueError('Name cannot be empty')
        if len(value) < 2:
            raise ValueError('Name must be at least 2 characters')
        return value.strip()
    
    @field_validator('age')
    @classmethod
    def validate_age(cls, value):
        if value < 18:
            raise ValueError('Age must be at least 18')
        if value > 100:
            raise ValueError('Age must be realistic (under 100)')
        return value
    
    @field_validator('salary')
    @classmethod
    def validate_salary(cls, value):
        if value <= 0:
            raise ValueError('Salary must be positive')
        if value > 10_000_000:
            raise ValueError('Salary seems unrealistic')
        return value
    
    @field_validator('country')
    @classmethod
    def validate_country(cls, value):
        valid_countries = ['Nigeria', 'Ghana', 'Kenya', 'South Africa', 'Egypt']
        if value not in valid_countries:
            raise ValueError(f'Country must be one of: {", ".join(valid_countries)}')
        return value
    
    @field_validator('phone')
    @classmethod
    def validate_phone(cls, value):
        if value is None:
            return value
        
        # Remove common formatting characters
        cleaned = value.replace(' ', '').replace('-', '').replace('+', '')
        
        if not cleaned.isdigit():
            raise ValueError('Phone must contain only digits')
        
        if len(cleaned) < 10 or len(cleaned) > 13:
            raise ValueError('Phone must be 10-13 digits')
        
        return cleaned

def clean_csv(input_file: str, output_file: str, error_file: str):
    """Clean CSV file and generate reports"""
    
    print("\n" + "="*70)
    print("🧹 CSV DATA CLEANER - Pydantic Validator")
    print("="*70)
    
    print(f"\n📂 Input file: {input_file}")
    
    # Read CSV
    try:
        with open(input_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
    except FileNotFoundError:
        print(f"\n❌ Error: File '{input_file}' not found")
        return
    
    print(f"📊 Total rows to process: {len(rows)}")
    
    # Process rows
    valid_records = []
    invalid_records = []
    
    print("\n🔍 Processing rows...")
    
    for i, row in enumerate(rows, 1):
        try:
            # Validate with Pydantic
            record = EmployeeRecord(**row)
            valid_records.append(record.model_dump())
            print(f"  ✅ Row {i}: {row['name']} - Valid")
            
        except ValidationError as e:
            # Collect errors
            errors = [f"{err['loc'][0]}: {err['msg']}" for err in e.errors()]
            invalid_records.append({
                'row_number': i,
                'data': row,
                'errors': errors
            })
            print(f"  ❌ Row {i}: {row.get('name', 'Unknown')} - Invalid ({len(errors)} errors)")
    
    # Statistics
    print("\n" + "="*70)
    print("📊 CLEANING RESULTS")
    print("="*70)
    print(f"  Total rows processed: {len(rows)}")
    print(f"  ✅ Valid records: {len(valid_records)}")
    print(f"  ❌ Invalid records: {len(invalid_records)}")
    print(f"  📈 Success rate: {len(valid_records)/len(rows)*100:.1f}%")
    
    # Save valid records
    if valid_records:
        with open(output_file, 'w', newline='') as f:
            fieldnames = valid_records[0].keys()
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(valid_records)
        
        print(f"\n💾 Clean data saved to: {output_file}")
    
    # Save error report
    if invalid_records:
        with open(error_file, 'w') as f:
            f.write("CSV DATA CLEANING ERROR REPORT\n")
            f.write("="*70 + "\n\n")
            
            for record in invalid_records:
                f.write(f"Row {record['row_number']}:\n")
                f.write(f"  Name: {record['data'].get('name', 'N/A')}\n")
                f.write(f"  Email: {record['data'].get('email', 'N/A')}\n")
                f.write(f"  Errors:\n")
                for error in record['errors']:
                    f.write(f"    • {error}\n")
                f.write("\n")
        
        print(f"📋 Error report saved to: {error_file}")
    
    # Show detailed errors
    if invalid_records:
        print("\n" + "="*70)
        print("❌ DETAILED ERRORS")
        print("="*70)
        
        for record in invalid_records[:5]:  # Show first 5
            print(f"\nRow {record['row_number']}: {record['data'].get('name', 'Unknown')}")
            for error in record['errors']:
                print(f"  • {error}")
        
        if len(invalid_records) > 5:
            print(f"\n... and {len(invalid_records) - 5} more errors (see {error_file})")

def show_sample_clean_data(output_file: str):
    """Display sample of cleaned data"""
    
    print("\n" + "="*70)
    print("📋 SAMPLE CLEAN DATA (First 3 records)")
    print("="*70)
    
    try:
        with open(output_file, 'r') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader, 1):
                if i > 3:
                    break
                print(f"\n{i}. {row['name']}")
                print(f"   Email: {row['email']}")
                print(f"   Age: {row['age']}")
                print(f"   Salary: ${float(row['salary']):,.2f}")
                print(f"   Country: {row['country']}")
                print(f"   Phone: {row.get('phone', 'N/A')}")
    except FileNotFoundError:
        print("No clean data file found.")

def main():
    input_file = 'messy_data.csv'
    output_file = 'clean_data.csv'
    error_file = 'error_report.txt'
    
    # Clean the CSV
    clean_csv(input_file, output_file, error_file)
    
    # Show sample of clean data
    show_sample_clean_data(output_file)
    
    print("\n" + "="*70)
    print("✅ CSV cleaning completed!")
    print("="*70)
    print("\n📁 Output files:")
    print(f"  • {output_file} - Clean validated data")
    print(f"  • {error_file} - Detailed error report")

if __name__ == "__main__":
    main()