# 0: White (Light)
# 1: Black (Dark)
import struct
import zlib
import struct
def initialize_matrix(version):
    size = 17 + (version) * 4
    matrix = [[None for _ in range(size)] for _ in range(size)]
    return matrix

def place_finder(matrix, start_row, start_col):
    for r in range(7):
        for c in range(7):
            matrix[start_row + r][start_col + c] = 1
    
    for r in range(1, 6):
        for c in range(1, 6):
            matrix[start_row + r][start_col + c] = 0
    
    for r in range(2, 5):
        for c in range(2, 5):
            matrix[start_row + r][start_col + c] = 1

def place_finder_patterns(matrix):
    place_finder(matrix, 0, 0)
    place_finder(matrix, 0, 14)
    place_finder(matrix, 14, 0)

def place_separators(matrix):
    for c in range(8):
        matrix[7][c] = 0
    for r in range(8):
        matrix[r][7] = 0

    for c in range(13, 21):
        matrix[7][c] = 0
    for r in range(8):
        matrix[r][13] = 0
    
    for c in range(8):
        matrix[13][c] = 0
    for r in range(13, 21):
        matrix[r][7] = 0

def place_timing_patterns(matrix):
    for i in range(8, 13):
        color = 1 if i % 2 == 0 else 0
        matrix[6][i] = color
        matrix[i][6] = color

def place_dark_module(matrix):
    matrix[13][8]=1

def reserve_format_areas(matrix):
    for r in range(21):
        if matrix[r][8] is None:
            matrix[r][8] = -1

    for c in range(21):
        if matrix[8][c] is None:
            matrix[8][c] = -1

def is_function_pattern(row, col):
    if row == 6 or col == 6: return True
    if row < 9 and col < 9: return True
    if row < 9 and col >= 13: return True
    if row >= 13 and col < 9: return True
    if row == 13 and col == 8: return True
    return False

def get_zigzag_coords(matrix):
    size = 21
    col = size - 1
    going_up = True
    
    while col > 0:
        if col == 6:
            col -= 1
            continue

        row_range = range(size - 1, -1, -1) if going_up else range(size)
        
        for r in row_range:
            for c in [col, col - 1]:
                if 0 <= r < size and 0 <= c < size:
                    if not is_function_pattern(r, c):
                        yield (r, c)
        
        col -= 2
        going_up = not going_up

def apply_mask(matrix, mask_id):
    masked_matrix = [row[:] for row in matrix]
    size = 21
    for r in range(size):
        for c in range(size):
            if is_function_pattern(r, c):
                continue
            
            invert = False
            if mask_id == 0: invert = (r + c) % 2 == 0
            elif mask_id == 1: invert = r % 2 == 0
            elif mask_id == 2: invert = c % 3 == 0
            elif mask_id == 3: invert = (r + c) % 3 == 0
            elif mask_id == 4: invert = (r // 2 + c // 3) % 2 == 0
            elif mask_id == 5: invert = ((r * c) % 2) + ((r * c) % 3) == 0
            elif mask_id == 6: invert = (((r * c) % 2) + ((r * c) % 3)) % 2 == 0
            elif mask_id == 7: invert = (((r + c) % 2) + ((r * c) % 3)) % 2 == 0
            
            if invert:
                val = masked_matrix[r][c]
                if val == 0: masked_matrix[r][c] = 1
                elif val == 1: masked_matrix[r][c] = 0
                
    return masked_matrix

def add_format_info(matrix, mask_id):
    format_strings = [
        "101010000010010", # Mask 0
        "101000100100101", # Mask 1
        "101111001111100", # Mask 2
        "101101101001011", # Mask 3
        "100010111111001", # Mask 4
        "100000011001110", # Mask 5
        "100111110010111", # Mask 6
        "100101010100000"  # Mask 7
    ]
    
    bits = format_strings[mask_id]
    
    coords = [
        (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
        (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)
    ]
    
    for i, (r, c) in enumerate(coords):
        matrix[r][c] = int(bits[i])

    for i in range(7):
        matrix[20 - i][8] = int(bits[i + 8])
        
    for i in range(8):
        matrix[8][20 - i] = int(bits[i])

    matrix[13][8] = 1

def save_image(matrix, filename="qr_code.ppm"):
    size = len(matrix)
    scale = 10 # Pixels per module
    border = 4 # Quiet zone modules
    
    full_size = (size + 2 * border) * scale
    
    with open(filename, "w") as f:
        f.write(f"P1\n{full_size} {full_size}\n")
        
        for _ in range(border * scale):
            line = "0 " * full_size
            f.write(line + "\n")
            
        for row in matrix:
            row_str = ""
            for cell in row:
                pixel = "1" if cell == 1 else "0"
                row_str += (pixel + " ") * scale
            
            full_line = ("0 " * (border * scale)) + row_str + ("0 " * (border * scale))
            
            for _ in range(scale):
                f.write(full_line + "\n")
                
        for _ in range(border * scale):
            line = "0 " * full_size
            f.write(line + "\n")
    
    print(f"Saved to {filename}")

def save_png(matrix, filename="qr_code.png"):
    size = len(matrix)
    scale = 10
    border = 4
    width = (size + 2*border) * scale
    height = width
    
    raw_data = bytearray()
    for r in range(height):
        mat_r = (r // scale) - border
        
        row_bytes = bytearray()
        row_bytes.append(0)
        
        for c in range(width):
            mat_c = (c // scale) - border
            
            is_black = False
            if 0 <= mat_r < size and 0 <= mat_c < size:
                if matrix[mat_r][mat_c] == 1:
                    is_black = True
            
            row_bytes.append(0 if is_black else 255)
            
        raw_data.extend(row_bytes)
        
    compressed_data = zlib.compress(raw_data)
    
    def make_chunk(chunk_type, data):
        return (struct.pack(">I", len(data)) + 
                chunk_type + 
                data + 
                struct.pack(">I", zlib.crc32(chunk_type + data) & 0xffffffff))


    png = b"\x89PNG\r\n\x1a\n"
    
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    png += make_chunk(b"IHDR", ihdr_data)
    
    png += make_chunk(b"IDAT", compressed_data)

    png += make_chunk(b"IEND", b"")
    
    with open(filename, "wb") as f:
        f.write(png)
        
    print(f"Saved to {filename}")

def calculate_penalty(matrix):
    score = 0
    size = 21
    
    for r in range(size):
        run = 1
        current = matrix[r][0]
        for c in range(1, size):
            val = matrix[r][c]
            if val == -1: val = 0
            
            if val == current:
                run += 1
            else:
                if run >= 5: score += 3 + (run - 5)
                run = 1
                current = val
        if run >= 5: score += 3 + (run - 5)

    for c in range(size):
        run = 1
        current = matrix[0][c]
        for r in range(1, size):
            val = matrix[r][c]
            if val == -1: val = 0
            
            if val == current:
                run += 1
            else:
                if run >= 5: score += 3 + (run - 5)
                run = 1
                current = val
        if run >= 5: score += 3 + (run - 5)
        
    for r in range(size - 1):
        for c in range(size - 1):
            val = matrix[r][c]
            if val == -1: val = 0
            if (matrix[r+1][c] == val and 
                matrix[r][c+1] == val and 
                matrix[r+1][c+1] == val):
                score += 3
    
    total_black = 0
    for r in range(size):
        for c in range(size):
            if matrix[r][c] == 1: total_black += 1
    
    percent = (total_black / (size * size)) * 100
    diff = abs(50 - percent)
    score += int(diff / 5) * 10
                
    return score

def place_data(matrix, data_bits):
    zigzag = get_zigzag_coords(matrix)
    count = 0
    for bit in data_bits:
        try:
            r, c = next(zigzag)
            matrix[r][c] = int(bit)
            count += 1
        except StopIteration:
            print(f"Error: Data overflow! Placed {count} bits before runnning out.")
            return

    for r, c in zigzag:
        matrix[r][c] = 0 

def print_matrix(matrix):
    print("\n")
    for row in matrix:
        line = ""
        for cell in row:
            if cell == 1:  line += "  "
            else:            line += "██"
        print(line)

def generate_qr(text, data_bits):
    print(f"Generating QR for: '{text}'")
    
    # 1. Initialize
    qr_matrix = initialize_matrix(version=1)
    place_finder_patterns(qr_matrix)
    place_separators(qr_matrix)
    place_timing_patterns(qr_matrix)
    place_dark_module(qr_matrix)
    
    # 2. Place Data
    place_data(qr_matrix, data_bits)
    
    # 3. Masking & Selection
    best_score = float('inf')
    best_matrix = None
    best_mask_id = -1
    
    print("Selecting Best Mask...")
    for mask_id in range(8):
        candidate = apply_mask(qr_matrix, mask_id)
        add_format_info(candidate, mask_id)
        score = calculate_penalty(candidate)
        
        if score < best_score:
            best_score = score
            best_matrix = candidate
            best_mask_id = mask_id
            
    print(f"Selected Mask {best_mask_id} (Score: {best_score})")
    print_matrix(best_matrix)
    
    # 4. Save
    save_png(best_matrix, "final_qr.png")

