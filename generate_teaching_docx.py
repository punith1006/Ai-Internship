"""
Professional DOCX Generator for Linux Basics Teaching Guide
Creates a beautifully formatted DOCX with proper styling, syntax highlighting, and callout boxes.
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
from docx.oxml.ns import qn
from docx.oxml import parse_xml, OxmlElement

# Mermaid diagram counter for unique filenames
MERMAID_COUNTER = 0
MERMAID_OUTPUT_DIR = "mermaid_images"
DIAGRAM_MAP = {
    1: "diagram_os_layers.png",
    2: "diagram_container_vs_vm.png",
    3: "diagram_permissions.png"
}

def add_mermaid_image(doc, mermaid_code):
    """Add a placeholder or the actual rendered image if it exists"""
    global MERMAID_COUNTER
    MERMAID_COUNTER += 1
    
    # Create output directory for diagram source files
    os.makedirs(MERMAID_OUTPUT_DIR, exist_ok=True)
    txt_path = os.path.join(MERMAID_OUTPUT_DIR, f"mermaid_diagram_{MERMAID_COUNTER}.txt")
    
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write(mermaid_code)
        
    png_name = DIAGRAM_MAP.get(MERMAID_COUNTER)
    if png_name and os.path.exists(png_name):
        try:
            para = doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.space_before = Pt(12)
            para.paragraph_format.space_after = Pt(12)
            run = para.add_run()
            run.add_picture(png_name, width=Inches(5.5))
            print(f"   [OK] Embedded actual rendered image: {png_name}")
            return True
        except Exception as e:
            print(f"   [WARN] Failed to embed actual image {png_name}: {e}")
            
    # Fallback to placeholder
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(12)
    para.paragraph_format.space_after = Pt(12)
    
    run = para.add_run(f"\n[PLACEHOLDER: Insert Mermaid Diagram {MERMAID_COUNTER} Here]\n(Source saved to: {MERMAID_OUTPUT_DIR}/mermaid_diagram_{MERMAID_COUNTER}.txt)\n")
    run.font.name = 'Calibri'
    run.font.size = Pt(11)
    run.font.italic = True
    run.font.bold = True
    run.font.color.rgb = RGBColor(128, 128, 128)
    
    print(f"   [OK] Added placeholder for Mermaid Diagram {MERMAID_COUNTER} (source saved to {txt_path})")
    return True

# Syntax highlighting colors
SYNTAX_COLORS = {
    'keyword': RGBColor(0, 0, 255),      # Blue for keywords
    'string': RGBColor(163, 21, 21),     # Red for strings
    'comment': RGBColor(0, 128, 0),      # Green for comments
    'command': RGBColor(128, 0, 128),    # Purple for CLI commands
    'default': RGBColor(50, 50, 50),     # Dark gray default
}

CLI_KEYWORDS = ['pwd', 'ls', 'cd', 'file', 'mkdir', 'touch', 'cp', 'mv', 'rm', 'cat', 'less', 
                'nano', 'vi', 'vim', 'grep', 'find', 'echo', 'export', 'env', 'printenv', 
                'ps', 'top', 'htop', 'df', 'du', 'ss', 'netstat', 'ping', 'curl', 'wget', 
                'apt', 'apt-get', 'nvidia-smi', 'watch', 'chmod', 'chown']

def set_table_borders(table, border_color='CCCCCC'):
    """Add subtle borders to all cells in a table"""
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else OxmlElement('w:tblPr')
    tblBorders = OxmlElement('w:tblBorders')
    
    for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), border_color)
        tblBorders.append(border)
    
    tblPr.append(tblBorders)
    if tbl.tblPr is None:
        tbl.insert(0, tblPr)

def set_cell_shading(cell, color):
    """Set background color for a cell"""
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color)
    cell._tc.get_or_add_tcPr().append(shading)

def tokenize_code(code_text, language=''):
    """Tokenize code for syntax highlighting"""
    tokens = []
    lines = code_text.split('\n')
    
    for line_idx, line in enumerate(lines):
        i = 0
        while i < len(line):
            # Check for comment
            if line[i] == '#':
                tokens.append(('comment', line[i:]))
                break
            # Check for strings
            elif line[i] in ['"', "'"]:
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
            # Check for identifier
            elif line[i].isalpha() or line[i] in ['_', '-']:
                j = i
                while j < len(line) and (line[j].isalnum() or line[j] in ['_', '-']):
                    j += 1
                word = line[i:j]
                if word in CLI_KEYWORDS:
                    tokens.append(('keyword', word))
                else:
                    tokens.append(('default', word))
                i = j
            else:
                tokens.append(('default', line[i]))
                i += 1
        
        if line_idx < len(lines) - 1:
            tokens.append(('default', '\n'))
    
    return tokens

def add_code_block(doc, code_text, language=''):
    """Add a code block with syntax highlighting and grey background"""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    cell = table.cell(0, 0)
    
    set_cell_shading(cell, 'F5F5F5')
    set_table_borders(table, 'DDDDDD')
    
    # Adjust padding/margins in code block
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m in ['top', 'left', 'bottom', 'right']:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), '144')  # padding in twentieths of a point (144 = 7.2 pt)
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

    para = cell.paragraphs[0]
    para.paragraph_format.space_before = Pt(4)
    para.paragraph_format.space_after = Pt(4)
    para.paragraph_format.line_spacing = Pt(12)
    
    tokens = tokenize_code(code_text, language)
    for token_type, text in tokens:
        run = para.add_run(text)
        run.font.name = 'Consolas'
        run.font.size = Pt(9.5)
        run.font.color.rgb = SYNTAX_COLORS.get(token_type, SYNTAX_COLORS['default'])
    
    # Empty space after table
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)

def add_callout_box(doc, text):
    """Add a styled callout box for tips and workflow examples"""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    
    # Soft light blue shading
    set_cell_shading(cell, 'F0F8FF')
    
    # Left thick border (Deep Blue), clear other borders
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else OxmlElement('w:tblPr')
    tblBorders = OxmlElement('w:tblBorders')
    
    left_border = OxmlElement('w:left')
    left_border.set(qn('w:val'), 'single')
    left_border.set(qn('w:sz'), '24')  # 3pt thickness
    left_border.set(qn('w:space'), '0')
    left_border.set(qn('w:color'), '1F4E79') # Deep blue
    tblBorders.append(left_border)
    
    for b in ['top', 'bottom', 'right', 'insideH', 'insideV']:
        border = OxmlElement(f'w:{b}')
        border.set(qn('w:val'), 'none')
        tblBorders.append(border)
    tblPr.append(tblBorders)
    
    # Add cell padding
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', '144'), ('bottom', '144'), ('left', '216'), ('right', '216')]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), val)
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

    para = cell.paragraphs[0]
    para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    para.paragraph_format.space_before = Pt(4)
    para.paragraph_format.space_after = Pt(4)
    
    # Clean indicator prefixes like '> 💡 ' or '> '
    clean_text = text.lstrip('>').strip()
    parts = process_bold_and_code(clean_text)
    
    for part_text, is_bold, is_code in parts:
        run = para.add_run(part_text)
        if is_code:
            run.font.name = 'Consolas'
            run.font.size = Pt(10)
        else:
            run.font.name = 'Calibri'
            run.font.size = Pt(10.5)
            run.font.italic = True
            run.font.color.rgb = RGBColor(31, 78, 121)
        
        if is_bold:
            run.font.bold = True
            
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)

def process_bold_and_code(text):
    """Extract bold markers and inline code from text, return list of (text, is_bold, is_code) tuples"""
    result = []
    pattern = r'(\*\*[^*]+\*\*|`[^`]+`)'
    parts = re.split(pattern, text)
    
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            result.append((part[2:-2], True, False))
        elif part.startswith('`') and part.endswith('`'):
            result.append((part[1:-1], False, True))
        elif part:
            result.append((part, False, False))
            
    return result

def add_formatted_paragraph(doc, text, font_size=11, is_bullet=False):
    """Add a paragraph with bold and inline code formatting"""
    if is_bullet:
        para = doc.add_paragraph(style='List Bullet')
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.space_after = Pt(3)
    else:
        para = doc.add_paragraph()
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.space_after = Pt(6)
        
    para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    
    parts = process_bold_and_code(text)
    
    for part_text, is_bold, is_code in parts:
        run = para.add_run(part_text)
        if is_code:
            run.font.name = 'Consolas'
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(199, 37, 78) # Nice reddish for inline code
        else:
            run.font.name = 'Calibri'
            run.font.size = Pt(font_size)
            run.font.color.rgb = RGBColor(30, 30, 30)
            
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

def add_table_from_data(doc, rows, header_color='EAEAEA'):
    """Create a properly formatted table with borders and shading"""
    if not rows:
        return
        
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, 'CCCCCC')
    
    for i, row_data in enumerate(rows):
        row = table.rows[i]
        for j, cell_text in enumerate(row_data):
            cell = row.cells[j]
            cell.paragraphs[0].clear()
            para = cell.paragraphs[0]
            para.paragraph_format.space_after = Pt(2)
            para.paragraph_format.space_before = Pt(2)
            
            parts = process_bold_and_code(cell_text)
            for part_text, is_bold, is_code in parts:
                run = para.add_run(part_text)
                run.font.name = 'Calibri'
                run.font.size = Pt(10)
                if is_bold or i == 0:
                    run.font.bold = True
                if is_code:
                    run.font.name = 'Consolas'
                    run.font.size = Pt(9)
            
            if i == 0:
                set_cell_shading(cell, header_color)
                
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)

def process_markdown(doc, md_content):
    """Parse and convert markdown content to docx elements"""
    lines = md_content.split('\n')
    i = 0
    in_code_block = False
    code_content = []
    code_lang = ''
    table_lines = []
    in_table = False
    in_callout = False
    callout_content = []
    
    while i < len(lines):
        line = lines[i]
        
        # Code block handling
        if line.strip().startswith('```'):
            if in_code_block:
                if code_lang.lower() == 'mermaid':
                    add_mermaid_image(doc, '\n'.join(code_content))
                else:
                    add_code_block(doc, '\n'.join(code_content), code_lang)
                code_content = []
                in_code_block = False
            else:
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
            rows = parse_markdown_table(table_lines)
            add_table_from_data(doc, rows)
            in_table = False
            table_lines = []
            
        # Callout (blockquote) handling
        if line.strip().startswith('>'):
            if not in_callout:
                in_callout = True
                callout_content = []
            callout_content.append(line)
            i += 1
            continue
        elif in_callout:
            add_callout_box(doc, ' '.join(callout_content))
            in_callout = False
            callout_content = []
            
        # Skip horizontal rules
        if line.strip() == '---':
            i += 1
            continue
            
        # Headers
        if line.startswith('# '):
            text = line[2:].strip()
            para = doc.add_paragraph()
            run = para.add_run(text)
            run.font.name = 'Calibri'
            run.font.size = Pt(20)
            run.font.bold = True
            run.font.color.rgb = RGBColor(31, 78, 121) # Deep blue
            para.paragraph_format.space_before = Pt(12)
            para.paragraph_format.space_after = Pt(6)
            i += 1
            continue
            
        if line.startswith('## '):
            text = line[3:].strip()
            # Force page break for major sections to keep it structured
            if i > 5:
                doc.add_page_break()
            para = doc.add_paragraph()
            run = para.add_run(text)
            run.font.name = 'Calibri'
            run.font.size = Pt(15)
            run.font.bold = True
            run.font.color.rgb = RGBColor(31, 78, 121)
            para.paragraph_format.space_before = Pt(18)
            para.paragraph_format.space_after = Pt(6)
            i += 1
            continue
            
        if line.startswith('### '):
            text = line[4:].strip()
            para = doc.add_paragraph()
            run = para.add_run(text)
            run.font.name = 'Calibri'
            run.font.size = Pt(12.5)
            run.font.bold = True
            run.font.color.rgb = RGBColor(31, 78, 121)
            para.paragraph_format.space_before = Pt(12)
            para.paragraph_format.space_after = Pt(4)
            i += 1
            continue
            
        if line.startswith('#### '):
            text = line[5:].strip()
            para = doc.add_paragraph()
            run = para.add_run(text)
            run.font.name = 'Calibri'
            run.font.size = Pt(11)
            run.font.bold = True
            run.font.color.rgb = RGBColor(60, 60, 60)
            para.paragraph_format.space_before = Pt(8)
            para.paragraph_format.space_after = Pt(2)
            i += 1
            continue
            
        # List items
        if line.strip().startswith('- ') or line.strip().startswith('* '):
            text = line.strip()[2:]
            add_formatted_paragraph(doc, text, font_size=10.5, is_bullet=True)
            i += 1
            continue
            
        # Regular paragraphs
        if line.strip():
            add_formatted_paragraph(doc, line.strip(), font_size=10.5)
            
        i += 1
        
    # Flush any trailing tables or callouts
    if in_table and table_lines:
        rows = parse_markdown_table(table_lines)
        add_table_from_data(doc, rows)
    if in_callout and callout_content:
        add_callout_box(doc, ' '.join(callout_content))

def main():
    import sys
    global DIAGRAM_MAP
    
    input_file = 'Linux_Basics_Teaching_Guide.md'
    output_path = 'Linux_Basics_Teaching_Guide.docx'
    
    if len(sys.argv) > 2:
        input_file = sys.argv[1]
        output_path = sys.argv[2]
        
    if 'Git_GitHub' in input_file:
        DIAGRAM_MAP = {
            1: "diagram_git_three_areas.png",
            2: "diagram_git_object_model.png",
            3: "diagram_git_dag.png"
        }
        
    print(f"Parsing {input_file}...")
    if not os.path.exists(input_file):
        print(f"[ERROR] Input file {input_file} not found!")
        return
        
    with open(input_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
        
    doc = Document()
    
    # 1 inch margins
    for section in doc.sections:
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        
    process_markdown(doc, md_content)
    
    doc.save(output_path)
    print(f"[DONE] File successfully saved to {output_path}")

if __name__ == '__main__':
    main()
