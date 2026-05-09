import cv2
import os
import time
import psutil
import numpy as np
from fpdf import FPDF
from datetime import datetime
from skimage.metrics import structural_similarity as ssim
from sklearn.metrics import mean_squared_error

def load_image(image_path, size=(256, 256)):
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(f"Cannot open or read the image file: {image_path}")
    return cv2.resize(image, size)

def compare_images(image1, image2):
    ssim_index, _ = ssim(image1, image2, full=True)
    mse_value = mean_squared_error(image1.flatten(), image2.flatten())
    return ssim_index, mse_value

def similarity_comment(similarity):
    if similarity < 25:
        return "Poor similarity"
    elif 25 <= similarity <= 50:
        return "Low similarity"
    elif 50 < similarity <= 75:
        return "Moderate similarity"
    else:
        return "High similarity"

def save_results_to_pdf(data, output_path):
    pdf = FPDF(orientation='L', unit='mm', format='A4')  # Landscape mode
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Add logo
    logo_path = os.path.abspath("fuoye.jpeg")
    if os.path.exists(logo_path):
        pdf.image(logo_path, x=260, y=8, w=25)  # Positioned top-right in landscape

    pdf.ln(10)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Fingerprint Similarity Report", ln=True, align="C")
    pdf.ln(10)

    # Table headers
    pdf.set_font("Arial", "B", 10)
    headers = ["Best Match", "Timestamp", "Similarity (%)", "MSE", "Inf Time (s)", "Inf Memory (MB)", "Comment"]
    col_widths = [50, 40, 30, 30, 30, 35, 60]

    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 10, header, 1, 0, "C")
    pdf.ln()

    # Table row
    pdf.set_font("Arial", "", 10)
    for i, value in enumerate(data):
        pdf.cell(col_widths[i], 10, str(value), 1, 0, "C")
    pdf.ln()

    pdf.output(output_path)
    print(f"\n📄 Report saved to: {output_path}")

def find_best_match_and_log(query_image_path, ground_truth_folder, threshold=90.0):
    try:
        query_image = load_image(query_image_path)
    except FileNotFoundError as e:
        print(e)
        return

    best_match = None
    best_score = -1
    best_file = ""
    best_mse = None

    process = psutil.Process(os.getpid())
    start_mem = process.memory_info().rss / (1024 ** 2)
    start_time = time.time()

    for filename in os.listdir(ground_truth_folder):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            try:
                gt_image_path = os.path.join(ground_truth_folder, filename)
                gt_image = load_image(gt_image_path)
                ssim_index, mse = compare_images(query_image, gt_image)
                score = ssim_index * 100

                if score > best_score and score >= threshold:
                    best_score = score
                    best_match = filename
                    best_mse = mse
            except Exception as e:
                print(f"Error comparing with {filename}: {e}")
                continue

    end_time = time.time()
    end_mem = process.memory_info().rss / (1024 ** 2)

    inference_time = round(end_time - start_time, 4)
    memory_used = round(end_mem - start_mem, 4)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if best_match:
        comment = similarity_comment(best_score)
        print(f"\n✅ Best Match: {best_match}")
        print(f"Similarity: {best_score:.2f}%")
        print(f"MSE: {best_mse:.4f}")
        print(f"Comment: {comment}")
    else:
        best_match = "None"
        best_score = 0.0
        best_mse = "-"
        comment = "No match above threshold"
        print(f"\n❌ No ground truth image met the similarity threshold of {threshold}%.")

    # Row data for the PDF
    row_data = [
        best_match,
        timestamp,
        f"{best_score:.2f}",
        f"{best_mse:.4f}" if best_mse else "-",
        str(inference_time),
        str(memory_used),
        comment
    ]

    # Save PDF to Documents
    documents_dir = os.path.join(os.path.expanduser("~"), "Documents")
    os.makedirs(documents_dir, exist_ok=True)
    output_pdf = os.path.join(documents_dir, "fingerprint_similarity_report.pdf")
    save_results_to_pdf(row_data, output_pdf)

# Test
query_image_path = "ground/cluster_6_126.jpg"
ground_truth_folder = "ground"
find_best_match_and_log(query_image_path, ground_truth_folder, threshold=90.0)
