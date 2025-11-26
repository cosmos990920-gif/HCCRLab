"""
用户批量导入服务
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from django.contrib.auth import get_user_model
from django.db import transaction
from io import BytesIO
import logging

User = get_user_model()
logger = logging.getLogger(__name__)


class UserImportService:
    """用户批量导入服务"""
    
    # 必填字段
    REQUIRED_FIELDS = ['username', 'email', 'first_name', 'last_name']
    
    # 可选字段
    OPTIONAL_FIELDS = ['student_id', 'phone_number', 'department', 'password']
    
    # 所有字段
    ALL_FIELDS = REQUIRED_FIELDS + OPTIONAL_FIELDS
    
    # Field names (English)
    FIELD_NAMES = {
        'username': 'Username',
        'email': 'Email',
        'first_name': 'First Name',
        'last_name': 'Last Name',
        'student_id': 'Student ID',
        'phone_number': 'Phone Number',
        'department': 'Department',
        'password': 'Password'
    }
    
    # Field descriptions
    FIELD_DESCRIPTIONS = {
        'username': 'Login username, required, must be unique',
        'email': 'Email address, required, must be unique',
        'first_name': 'First name, required',
        'last_name': 'Last name, required',
        'student_id': 'Student ID, optional, must be unique if provided',
        'phone_number': 'Contact phone number, optional',
        'department': 'Department, optional',
        'password': 'Login password, optional, default is password123'
    }
    
    @classmethod
    def generate_template(cls):
        """Generate Excel import template"""
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "User Import Template"
        
        # 设置列宽
        column_widths = {
            'A': 20,  # username
            'B': 30,  # email
            'C': 15,  # first_name
            'D': 15,  # last_name
            'E': 20,  # student_id
            'F': 20,  # phone
            'G': 20,  # department
            'H': 20,  # password
        }
        
        for col, width in column_widths.items():
            ws.column_dimensions[col].width = width
        
        # Style definitions
        header_fill = PatternFill(start_color="D82027", end_color="D82027", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)
        required_fill = PatternFill(start_color="FFE6E6", end_color="FFE6E6", fill_type="solid")
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Row 1: Field names (header)
        for idx, field in enumerate(cls.ALL_FIELDS, start=1):
            cell = ws.cell(row=1, column=idx)
            cell.value = cls.FIELD_NAMES[field]
            if field in cls.REQUIRED_FIELDS:
                cell.value += " *"
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = border
        
        # Row 2: Field descriptions
        for idx, field in enumerate(cls.ALL_FIELDS, start=1):
            cell = ws.cell(row=2, column=idx)
            cell.value = cls.FIELD_DESCRIPTIONS[field]
            cell.font = Font(size=9, italic=True, color="666666")
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            cell.border = border
        
        # Row 3: Example data
        example_data = {
            'username': 'zhangsan',
            'email': 'zhangsan@example.com',
            'first_name': 'San',
            'last_name': 'Zhang',
            'student_id': 'S20240001',
            'phone_number': '+447700900000',
            'department': 'Computer Science',
            'password': 'password123'
        }
        
        for idx, field in enumerate(cls.ALL_FIELDS, start=1):
            cell = ws.cell(row=3, column=idx)
            cell.value = example_data[field]
            if field in cls.REQUIRED_FIELDS:
                cell.fill = required_fill
            cell.border = border
        
        # Freeze first two rows
        ws.freeze_panes = 'A3'
        
        # Set row heights
        ws.row_dimensions[1].height = 25
        ws.row_dimensions[2].height = 40
        
        # Save to memory
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        
        return output
    
    @classmethod
    def validate_row(cls, row_data, row_num):
        """Validate single row data"""
        errors = []
        
        # Check required fields
        for field in cls.REQUIRED_FIELDS:
            if not row_data.get(field) or str(row_data[field]).strip() == '':
                errors.append(f"Row {row_num}: {cls.FIELD_NAMES[field]} is required")
        
        # Validate email format
        email = row_data.get('email', '').strip()
        if email and '@' not in email:
            errors.append(f"Row {row_num}: Invalid email format")
        
        # Validate username format (only letters, numbers, underscore, dot)
        username = row_data.get('username', '').strip()
        if username and not username.replace('_', '').replace('.', '').isalnum():
            errors.append(f"Row {row_num}: Username can only contain letters, numbers, underscore and dot")
        
        return errors
    
    @classmethod
    def import_users(cls, file_content):
        """Import users from Excel file"""
        results = {
            'success': 0,
            'failed': 0,
            'errors': [],
            'details': []
        }
        
        try:
            # Read Excel file
            wb = openpyxl.load_workbook(BytesIO(file_content))
            ws = wb.active
            
            # Skip first two rows (header and description)
            rows = list(ws.iter_rows(min_row=3, values_only=True))
            
            if not rows:
                results['errors'].append('No data found in Excel file')
                return results
            
            # Batch import
            with transaction.atomic():
                for row_num, row in enumerate(rows, start=3):
                    # Skip empty rows
                    if not any(row):
                        continue
                    
                    # Build data dictionary
                    row_data = {}
                    for idx, field in enumerate(cls.ALL_FIELDS):
                        value = row[idx] if idx < len(row) else None
                        row_data[field] = str(value).strip() if value else ''
                    
                    # Validate data
                    validation_errors = cls.validate_row(row_data, row_num)
                    if validation_errors:
                        results['failed'] += 1
                        results['errors'].extend(validation_errors)
                        results['details'].append({
                            'row': row_num,
                            'username': row_data.get('username', ''),
                            'status': 'failed',
                            'error': '; '.join(validation_errors)
                        })
                        continue
                    
                    # Check if username already exists
                    username = row_data['username']
                    if User.objects.filter(username=username).exists():
                        error_msg = f"Row {row_num}: Username '{username}' already exists"
                        results['failed'] += 1
                        results['errors'].append(error_msg)
                        results['details'].append({
                            'row': row_num,
                            'username': username,
                            'status': 'failed',
                            'error': error_msg
                        })
                        continue
                    
                    # Check if email already exists
                    email = row_data['email']
                    if User.objects.filter(email=email).exists():
                        error_msg = f"Row {row_num}: Email '{email}' already exists"
                        results['failed'] += 1
                        results['errors'].append(error_msg)
                        results['details'].append({
                            'row': row_num,
                            'username': username,
                            'status': 'failed',
                            'error': error_msg
                        })
                        continue
                    
                    # Check if student_id already exists (if provided)
                    student_id = row_data.get('student_id', '').strip()
                    if student_id and User.objects.filter(student_id=student_id).exists():
                        error_msg = f"Row {row_num}: Student ID '{student_id}' already exists"
                        results['failed'] += 1
                        results['errors'].append(error_msg)
                        results['details'].append({
                            'row': row_num,
                            'username': username,
                            'status': 'failed',
                            'error': error_msg
                        })
                        continue
                    
                    try:
                        # Create user
                        password = row_data.get('password', '').strip() or 'password123'
                        phone_number = row_data.get('phone_number', '').strip() or ''
                        department = row_data.get('department', '').strip() or ''
                        
                        user = User.objects.create_user(
                            username=username,
                            email=email,
                            password=password,
                            first_name=row_data['first_name'],
                            last_name=row_data['last_name'],
                            student_id=student_id if student_id else '',
                            phone_number=phone_number,
                            department=department
                        )
                        
                        results['success'] += 1
                        results['details'].append({
                            'row': row_num,
                            'username': username,
                            'status': 'success',
                            'user_id': str(user.id)
                        })
                        
                        logger.info(f"Successfully imported user: {username}")
                        
                    except Exception as e:
                        error_msg = f"Row {row_num}: Failed to create user - {str(e)}"
                        results['failed'] += 1
                        results['errors'].append(error_msg)
                        results['details'].append({
                            'row': row_num,
                            'username': username,
                            'status': 'failed',
                            'error': str(e)
                        })
                        logger.error(f"Failed to import user {username}: {str(e)}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error importing users: {str(e)}", exc_info=True)
            results['errors'].append(f'Import failed: {str(e)}')
            return results
