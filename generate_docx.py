"""
Professional DOCX Generator for Technical Report v2
Creates a well-formatted DOCX with proper styling, syntax highlighting, and hyperlinks
"""

import re
import os
import subprocess
import tempfile
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
from docx.oxml.shared import OxmlElement

# Mermaid diagram counter for unique filenames
MERMAID_COUNTER = 0
MERMAID_OUTPUT_DIR = "mermaid_images"

def render_mermaid_to_png(mermaid_code, output_path):
    """Render Mermaid diagram to PNG using mermaid-cli"""
    # Create temp file for mermaid code
    with tempfile.NamedTemporaryFile(mode='w', suffix='.mmd', delete=False, encoding='utf-8') as f:
        f.write(mermaid_code)
        temp_mmd = f.name
    
    try:
        # Run mmdc via npx to convert to PNG with higher resolution
        result = subprocess.run(
            ['npx', '-y', 'mmdc', '-i', temp_mmd, '-o', output_path, '-b', 'white', '-s', '4', '-w', '1600'],
            capture_output=True,
            text=True,
            timeout=120,
            shell=True  # Required for npx on Windows
        )
        if result.returncode != 0:
            print(f"   [WARN] Mermaid rendering failed: {result.stderr[:200]}")
            return False
        return True
    except FileNotFoundError:
        print("   [WARN] mmdc not found. Install with: npm install -g @mermaid-js/mermaid-cli")
        return False
    except subprocess.TimeoutExpired:
        print("   [WARN] Mermaid rendering timed out")
        return False
    finally:
        # Clean up temp file
        if os.path.exists(temp_mmd):
            os.remove(temp_mmd)

def add_mermaid_image(doc, mermaid_code):
    """Convert Mermaid code to PNG and add to document"""
    global MERMAID_COUNTER
    MERMAID_COUNTER += 1
    
    # Ensure output directory exists
    os.makedirs(MERMAID_OUTPUT_DIR, exist_ok=True)
    
    output_path = os.path.join(MERMAID_OUTPUT_DIR, f"mermaid_{MERMAID_COUNTER}.png")
    
    if render_mermaid_to_png(mermaid_code, output_path):
        # Add image to document
        try:
            para = doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run()
            run.add_picture(output_path, width=Inches(6.5))
            print(f"   [OK] Added Mermaid diagram {MERMAID_COUNTER}")
            return True
        except Exception as e:
            print(f"   [WARN] Failed to embed image: {e}")
    
    # Fallback: add code as text block
    print(f"   [FALLBACK] Adding Mermaid {MERMAID_COUNTER} as code block")
    add_code_block(doc, mermaid_code, 'mermaid')
    return False


# Syntax highlighting colors
SYNTAX_COLORS = {
    'keyword': RGBColor(128, 0, 0),      # Dark red for keywords
    'string': RGBColor(163, 21, 21),     # Red for strings
    'comment': RGBColor(0, 128, 0),      # Green for comments
    'function': RGBColor(0, 0, 139),     # Dark blue for functions
    'number': RGBColor(9, 134, 88),      # Teal for numbers
    'type': RGBColor(43, 145, 175),      # Cyan for types
    'default': RGBColor(0, 0, 0),        # Black default
}

# Keywords for different languages
PYTHON_KEYWORDS = ['def', 'class', 'if', 'else', 'elif', 'for', 'while', 'return', 'import', 'from', 
                   'async', 'await', 'try', 'except', 'finally', 'with', 'as', 'None', 'True', 'False',
                   'and', 'or', 'not', 'in', 'is', 'lambda', 'self', 'cls', 'raise', 'yield', 'pass']
JS_KEYWORDS = ['const', 'let', 'var', 'function', 'async', 'await', 'return', 'if', 'else', 'for', 
               'while', 'class', 'export', 'import', 'from', 'default', 'new', 'this', 'try', 'catch',
               'throw', 'typeof', 'instanceof', 'true', 'false', 'null', 'undefined']
SQL_KEYWORDS = ['SELECT', 'FROM', 'WHERE', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'TABLE', 'INDEX',
                'PRIMARY', 'KEY', 'FOREIGN', 'REFERENCES', 'JOIN', 'LEFT', 'RIGHT', 'INNER', 'OUTER',
                'ON', 'AND', 'OR', 'NOT', 'NULL', 'DEFAULT', 'UNIQUE', 'INT', 'STRING', 'BOOLEAN']

def set_table_borders(table):
    """Add borders to all cells in a table"""
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else OxmlElement('w:tblPr')
    tblBorders = OxmlElement('w:tblBorders')
    
    for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), '000000')
        tblBorders.append(border)
    
    tblPr.append(tblBorders)
    if tbl.tblPr is None:
        tbl.insert(0, tblPr)

def set_cell_shading(cell, color):
    """Set background color for a cell"""
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color)
    cell._tc.get_or_add_tcPr().append(shading)

def add_hyperlink(paragraph, text, url):
    """Add a clickable hyperlink to a paragraph"""
    part = paragraph.part
    r_id = part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), r_id)
    
    run = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '0563C1')
    rPr.append(color)
    
    underline = OxmlElement('w:u')
    underline.set(qn('w:val'), 'single')
    rPr.append(underline)
    
    run.append(rPr)
    text_elem = OxmlElement('w:t')
    text_elem.text = text
    run.append(text_elem)
    hyperlink.append(run)
    
    paragraph._p.append(hyperlink)

def tokenize_code(code_text, language=''):
    """Tokenize code for syntax highlighting"""
    tokens = []
    lang = language.lower()
    
    # Choose keywords based on language
    if lang in ['python', 'py']:
        keywords = PYTHON_KEYWORDS
    elif lang in ['typescript', 'ts', 'javascript', 'js', 'tsx', 'jsx']:
        keywords = JS_KEYWORDS
    elif lang in ['sql', 'prisma']:
        keywords = SQL_KEYWORDS + ['model', 'datasource', 'generator', 'provider', 'relation', 'fields', 'references']
    else:
        keywords = PYTHON_KEYWORDS + JS_KEYWORDS
    
    lines = code_text.split('\n')
    
    for line_idx, line in enumerate(lines):
        i = 0
        while i < len(line):
            # Check for string (single or double quotes)
            if line[i] in ['"', "'"]:
                quote = line[i]
                j = i + 1
                while j < len(line) and line[j] != quote:
                    if line[j] == '\\' and j + 1 < len(line):
                        j += 2
                    else:
                        j += 1
                if j < len(line):
                    j += 1
                tokens.append(('string', line[i:j]))
                i = j
            # Check for comment
            elif line[i:i+2] == '//' or line[i] == '#':
                tokens.append(('comment', line[i:]))
                break
            # Check for identifier/keyword
            elif line[i].isalpha() or line[i] == '_':
                j = i
                while j < len(line) and (line[j].isalnum() or line[j] == '_'):
                    j += 1
                word = line[i:j]
                if word in keywords:
                    tokens.append(('keyword', word))
                elif word[0].isupper():
                    tokens.append(('type', word))
                else:
                    tokens.append(('default', word))
                i = j
            # Check for number
            elif line[i].isdigit():
                j = i
                while j < len(line) and (line[j].isdigit() or line[j] == '.'):
                    j += 1
                tokens.append(('number', line[i:j]))
                i = j
            else:
                # Other characters
                tokens.append(('default', line[i]))
                i += 1
        
        # Add newline between lines (except last)
        if line_idx < len(lines) - 1:
            tokens.append(('default', '\n'))
    
    return tokens

def add_code_block(doc, code_text, language=''):
    """Add a code block with syntax highlighting and gray background"""
    # Create a table with single cell for the code block
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    cell = table.cell(0, 0)
    
    # Set cell background to light gray
    set_cell_shading(cell, 'F5F5F5')
    
    # Add border
    set_table_borders(table)
    
    # Clear default paragraph
    para = cell.paragraphs[0]
    para.paragraph_format.space_before = Pt(6)
    para.paragraph_format.space_after = Pt(6)
    para.paragraph_format.left_indent = Pt(10)
    para.paragraph_format.line_spacing = Pt(14)
    
    # Tokenize and add colored text
    tokens = tokenize_code(code_text, language)
    
    for token_type, text in tokens:
        run = para.add_run(text)
        run.font.name = 'Consolas'
        run.font.size = Pt(9)
        run.font.color.rgb = SYNTAX_COLORS.get(token_type, SYNTAX_COLORS['default'])
    
    # Add space after
    doc.add_paragraph()

def add_page_break(doc):
    """Add a page break"""
    para = doc.add_paragraph()
    run = para.add_run()
    run.add_break(WD_BREAK.PAGE)

def process_bold_and_code(text):
    """Extract bold markers and inline code from text, return list of (text, is_bold, is_code) tuples"""
    result = []
    pattern = r'(\*\*[^*]+\*\*|`[^`]+`)'
    parts = re.split(pattern, text)
    
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            # Bold text
            result.append((part[2:-2], True, False))
        elif part.startswith('`') and part.endswith('`'):
            # Inline code
            result.append((part[1:-1], False, True))
        elif part:
            result.append((part, False, False))
    
    return result

def add_formatted_paragraph(doc, text, font_size=11, is_bullet=False, is_number=False):
    """Add a paragraph with bold and inline code formatting"""
    if is_bullet:
        para = doc.add_paragraph(style='List Bullet')
    elif is_number:
        para = doc.add_paragraph(style='List Number')
    else:
        para = doc.add_paragraph()
    
    para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    para.paragraph_format.space_after = Pt(6)
    
    # Process bold and inline code
    parts = process_bold_and_code(text)
    
    for part_text, is_bold, is_code in parts:
        run = para.add_run(part_text)
        if is_code:
            run.font.name = 'Consolas'
            run.font.size = Pt(10)
            # Add light gray background for inline code
        else:
            run.font.name = 'Times New Roman'
            run.font.size = Pt(font_size)
        
        if is_bold:
            run.font.bold = True
    
    return para

def parse_markdown_table(lines):
    """Parse markdown table into list of rows"""
    rows = []
    for line in lines:
        if '|' in line and not line.strip().startswith('|--') and not re.match(r'^\|[-:\s|]+\|$', line.strip()):
            cells = [c.strip() for c in line.split('|')[1:-1]]
            if cells:
                rows.append(cells)
    return rows

def add_table_from_data(doc, rows, header_color='D9E2F3'):
    """Create a properly formatted table with bold text processing"""
    if not rows:
        return
    
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    
    # Add borders
    set_table_borders(table)
    
    for i, row_data in enumerate(rows):
        row = table.rows[i]
        for j, cell_text in enumerate(row_data):
            cell = row.cells[j]
            
            # Clear default paragraph
            cell.paragraphs[0].clear()
            para = cell.paragraphs[0]
            
            # Process bold markers in cell text
            parts = process_bold_and_code(cell_text)
            
            for part_text, is_bold, is_code in parts:
                run = para.add_run(part_text)
                run.font.name = 'Times New Roman'
                run.font.size = Pt(11)
                if is_bold or i == 0:  # Header row always bold
                    run.font.bold = True
                if is_code:
                    run.font.name = 'Consolas'
            
            # Style header row
            if i == 0:
                set_cell_shading(cell, header_color)
    
    doc.add_paragraph()

def process_markdown(doc, md_content):
    """Process markdown content and add to document"""
    lines = md_content.split('\n')
    i = 0
    in_code_block = False
    code_content = []
    code_lang = ''
    table_lines = []
    in_table = False
    
    # Track major sections for page breaks
    major_sections = ['CHAPTER 1:', 'CHAPTER 2:', 'CHAPTER 3:', 'CHAPTER 4:', 'CHAPTER 5:', 
                      'CHAPTER 6:', 'CHAPTER 7:', 'CHAPTER 8:', 'CHAPTER 9:', 'CHAPTER 10:',
                      'APPENDICES', 'BIBLIOGRAPHY', 'DECLARATION', 'ACKNOWLEDGEMENT', 
                      'ABSTRACT', 'TABLE OF CONTENTS', 'LIST OF FIGURES', 'LIST OF TABLES']
    
    while i < len(lines):
        line = lines[i]
        
        # Code block handling
        if line.strip().startswith('```'):
            if in_code_block:
                # End code block
                if code_lang.lower() == 'mermaid':
                    # Render Mermaid diagram as image
                    add_mermaid_image(doc, '\n'.join(code_content))
                else:
                    add_code_block(doc, '\n'.join(code_content), code_lang)
                code_content = []
                in_code_block = False
            else:
                # Start code block
                in_code_block = True
                code_lang = line.strip()[3:]
            i += 1
            continue
        
        if in_code_block:
            code_content.append(line)
            i += 1
            continue
        
        # Table handling
        if '|' in line and line.strip().startswith('|'):
            if not in_table:
                in_table = True
                table_lines = []
            table_lines.append(line)
            i += 1
            continue
        elif in_table:
            # End of table
            rows = parse_markdown_table(table_lines)
            add_table_from_data(doc, rows)
            in_table = False
            table_lines = []
            # Don't increment i, process current line
        
        # Skip horizontal rules
        if line.strip() == '---':
            i += 1
            continue
        
        # Check for major sections requiring page break
        line_upper = line.upper()
        needs_page_break = False
        for section in major_sections:
            if section in line_upper and line.startswith('#'):
                needs_page_break = True
                break
        
        if needs_page_break and i > 10:  # Don't add page break at very start
            add_page_break(doc)
        
        # Chapter heading (# CHAPTER or # SMS SPAM FILTER or # TRAFFIC)
        if line.startswith('# CHAPTER') or line.startswith('# SMS SPAM FILTER') or line.startswith('# TRAFFIC') or line.startswith('# DECLARATION') or line.startswith('# ACKNOWLEDGEMENT') or line.startswith('# ABSTRACT') or line.startswith('# TABLE OF') or line.startswith('# LIST OF') or line.startswith('# APPENDICES') or line.startswith('# BIBLIOGRAPHY'):
            text = line.lstrip('#').strip()
            para = doc.add_paragraph(text, style='Heading 1')
            para.paragraph_format.space_before = Pt(24)
            para.paragraph_format.space_after = Pt(12)
            for run in para.runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(16)
                run.font.bold = True
                run.font.color.rgb = RGBColor(0, 0, 0)  # Black color
            i += 1
            continue
        
        # Section heading (## )
        if line.startswith('## '):
            text = line.lstrip('#').strip()
            para = doc.add_paragraph(text, style='Heading 2')
            para.paragraph_format.space_before = Pt(18)
            para.paragraph_format.space_after = Pt(6)
            for run in para.runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(14)
                run.font.bold = True
                run.font.color.rgb = RGBColor(0, 0, 0)  # Black color
            i += 1
            continue
        
        # Subsection heading (### )
        if line.startswith('### '):
            text = line.lstrip('#').strip()
            para = doc.add_paragraph(text, style='Heading 3')
            para.paragraph_format.space_before = Pt(12)
            para.paragraph_format.space_after = Pt(6)
            for run in para.runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(12)
                run.font.bold = True
                run.font.color.rgb = RGBColor(0, 0, 0)  # Black color
            i += 1
            continue
        
        # Subsubsection heading (#### )
        if line.startswith('#### '):
            text = line.lstrip('#').strip()
            para = doc.add_paragraph()
            run = para.add_run(text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0, 0, 0)  # Black color
            para.paragraph_format.space_before = Pt(10)
            para.paragraph_format.space_after = Pt(4)
            i += 1
            continue
        
        # Title page special handling
        if line.startswith('# ') and not line.startswith('# CHAPTER'):
            text = line.lstrip('#').strip()
            para = doc.add_paragraph(text, style='Title')
            para.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                run.font.color.rgb = RGBColor(0, 0, 0)  # Black color
            i += 1
            continue
        
        # Bullet points
        if line.strip().startswith('- ') or line.strip().startswith('* '):
            text = line.strip()[2:]
            add_formatted_paragraph(doc, text, font_size=11, is_bullet=True)
            i += 1
            continue
        
        # Numbered lists - treat as bullets to avoid running numbering
        if re.match(r'^\d+\.\s', line.strip()):
            text = re.sub(r'^\d+\.\s', '', line.strip())
            add_formatted_paragraph(doc, text, font_size=11, is_bullet=True)
            i += 1
            continue
        
        # Regular paragraph
        if line.strip():
            text = line.strip()
            
            # Handle [PLACEHOLDER: ...] markers
            if '[PLACEHOLDER:' in text:
                para = doc.add_paragraph()
                run = para.add_run(text)
                run.font.name = 'Times New Roman'
                run.font.size = Pt(11)
                run.font.italic = True
                run.font.color.rgb = RGBColor(128, 128, 128)
            # Handle hyperlinks
            elif text.startswith('http://') or text.startswith('https://'):
                para = doc.add_paragraph()
                add_hyperlink(para, text, text)
            else:
                add_formatted_paragraph(doc, text, font_size=11)
        
        i += 1
    
    # Handle any remaining table
    if in_table and table_lines:
        rows = parse_markdown_table(table_lines)
        add_table_from_data(doc, rows)

def create_report():
    """Main function to create the report"""
    print("Creating professionally styled DOCX report v2...")
    
    # Read markdown content
    with open('Technical_Report_Complete.md', 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # Create document
    doc = Document()
    
    # Set page margins
    for section in doc.sections:
        section.left_margin = Cm(2.54)  # 1 inch
        section.right_margin = Cm(2.54)
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
    
    # Process markdown content
    process_markdown(doc, md_content)
    
    # Save document
    output_path = 'Technical_Report_Trimmed.docx'
    doc.save(output_path)
    print(f"[DONE] Report saved to: {output_path}")
    print("   - Major sections start on new pages")
    print("   - Body text is 11pt Times New Roman")
    print("   - Headings are black color")
    print("   - Tables have proper borders")
    print("   - Code blocks have syntax highlighting")
    print("   - Bold text properly formatted")

if __name__ == '__main__':
    create_report()
