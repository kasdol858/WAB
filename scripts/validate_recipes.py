
import os
import re
import argparse

def validate_recipe(filepath):
    errors = []
    filename = os.path.basename(filepath)

    # Check filename
    if not re.match(r'^[a-z0-9-]+.md$', filename):
        errors.append(f"Invalid filename: '{filename}'. Filenames should be all lowercase with words separated by hyphens. Suggestion: Rename the file to follow the convention (e.g., 'my-recipe.md').")

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check for front matter
    if not content.startswith('---'):
        errors.append("Missing front matter. Suggestion: Add a YAML front matter block (e.g., '---\\ntitle: My Recipe\\n---') at the beginning of the file.")

    # Check for required sections
    if '## Ingredients' not in content:
        errors.append("Missing '## Ingredients' section. Suggestion: Add a '## Ingredients' heading to the file.")
    if '## Directions' not in content:
        errors.append("Missing '## Directions' section. Suggestion: Add a '## Directions' heading to the file.")

    # Check for image links
    for match in re.finditer(r'!\[.*?\]\((.*?)\)', content):
        image_path = match.group(1)
        if not image_path.startswith('/pix/'):
            errors.append(f"Invalid image path: '{image_path}'. Image paths should start with '/pix/'. Suggestion: Update the link to point to the correct directory (e.g., '/pix/my-image.webp').")
        if not image_path.endswith('.webp'):
            errors.append(f"Invalid image format: '{image_path}'. Images should be in .webp format. Suggestion: Convert the image to .webp and update the link.")

    # Check for unnecessary blank lines in lists
    for section in ['Ingredients', 'Directions']:
        if f'## {section}' in content:
            section_content_match = re.search(fr'## {section}(.*?)(?=## |\Z)', content, re.DOTALL)
            if section_content_match:
                section_content = section_content_match.group(1)
                if '\n\n-' in section_content or '\n\n1.' in section_content:
                    errors.append(f"Unnecessary blank lines in '{section}' section. Suggestion: Remove the extra blank lines between list items to improve readability.")

    return errors

def main():
    parser = argparse.ArgumentParser(description='Validate recipe markdown files.')
    parser.add_argument('directory', help='The directory containing the recipe files.')
    args = parser.parse_args()

    recipe_dir = args.directory
    has_errors = False
    for filename in os.listdir(recipe_dir):
        if filename.endswith('.md'):
            filepath = os.path.join(recipe_dir, filename)
            errors = validate_recipe(filepath)
            if errors:
                has_errors = True
                print(f"--- {filename} ---")
                for error in errors:
                    print(f"- {error}")
                print()

    if has_errors:
        exit(1)

if __name__ == '__main__':
    main()
