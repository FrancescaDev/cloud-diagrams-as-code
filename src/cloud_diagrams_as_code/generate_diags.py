import os
from PIL import Image
from diagrams import Cluster, Diagram
from diagrams.aws.compute import EC2
from diagrams.aws.network import ELB

def main() -> None:
   # ----- Paths Configuration -----
   # Step up two levels from src/aws_diagrams to reach root directory to ensure paths work correctly when executing 'uv run' from the root.
   ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

   # Local raw high-res working dir (ignored by Git)
   output_dir = os.path.join(ROOT_DIR, "diagram-png")

   # Public example dir for optimized GitHub assets (tracked by Git)
   example_dir = os.path.join(ROOT_DIR, "diagram-png-example")

   # Path to main repo documentation
   readme_path = os.path.join(ROOT_DIR, "README.md")

   # Ensure directories exist before generating images to prevent Python FileNotFoundError
   os.makedirs(output_dir, exist_ok=True)
   os.makedirs(example_dir, exist_ok=True)

   # ----- Step 1: Generate the raw diagrams -----
   raw_path = os.path.join(output_dir, "aws_infra")

   # show=False prevents Graphviz from trying to open a local image preview  window
   with Diagram("Simple AWS Architecture", show=False, filename=raw_path):
      load_balancer = ELB("ALB")
      web_servers = [EC2("Web Server 1"), EC2("Web Server 2")]
      load_balancer >> web_servers

   # ----- Step 2: Compress diagram image into example dir 
   source_image_path = f"{raw_path}.png"
   compressed_image_path = os.path.join(example_dir, "aws_infra_optimized.png")

   with Image.open(source_image_path) as img:
      # Convert image to "P" (palette-based mode) with an adaptive 256-color map.
      # This keeps diagram graphics sharp while slashing binary file size by 60-80% for Git/GitHub.
      optimized_img = img.convert("P", palette=Image.ADAPTIVE, colors=256)
      optimized_img.save(compressed_image_path, optimize=True)

   print(f"Compressed image saved to: {compressed_image_path}")

   # ----- Step 3: Programmatically update the README.md -----
   # Relative link path designed for GitHub Markdown rendering engine
   markdown_link_path = "diagram-png-example/aws_infra_optimized.png"
   markdown_image_link = f"\n![AWS Architecture Hierarchy] ({markdown_link_path})\n"

   if os.path.exists(readme_path):
      with open(readme_path, "r") as f:
         content = f.read()
   else:
      # Fallback template if README does not exist yet
      content = "# My AWS Diagrams Project\n\nGenerated infrastructure maps.\n"

   # Prevent the script from appending duplicate markdown links on multiple executions
   if markdown_image_link not in content:
      with open(readme_path, "a") as f:
         f.write(markdown_image_link)
      print("README.md updated with the new diagram link!")
   else:
      print("README.md already contains this diagram link.")

if __name__ == "__main__":
   main()