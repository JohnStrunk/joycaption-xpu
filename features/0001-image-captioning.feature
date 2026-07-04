Feature: Image Captioning CLI
  As a developer training diffusion models
  I want to automatically caption my images using JoyCaption Beta One
  So that I can quickly prepare high-quality training datasets with custom/quantized models on my local GPU.

  Rule: The joycaption-cli shall caption an image using JoyCaption Beta One.

    Scenario: Caption a single image
      Given a valid image file named "test_image.jpg"
      And the JoyCaption Beta One model is mocked to return "A high-quality photo of a cute kitten"
      When we run the CLI with input "test_image.jpg"
      Then the CLI shall exit with code 0
      And the stdout shall contain "A high-quality photo of a cute kitten"
      And a caption file "test_image.txt" shall be created adjacent to "test_image.jpg"
      And the content of "test_image.txt" shall be "A high-quality photo of a cute kitten"

  Rule: When the user specifies a directory, the joycaption-cli shall batch caption all images in the directory.

    Scenario: Batch caption a directory of images
      Given a directory named "dataset_dir" containing:
        | filename    |
        | image1.jpg  |
        | image2.png  |
      And the JoyCaption Beta One model is mocked to return "A detailed description"
      When we run the CLI with input "dataset_dir"
      Then the CLI shall exit with code 0
      And caption files "image1.txt" and "image2.txt" shall be created adjacent to their respective images
      And the content of "image1.txt" shall be "A detailed description"
      And the content of "image2.txt" shall be "A detailed description"

  Rule: If an input file is not a valid image, then the joycaption-cli shall print an error and skip the file.

    Scenario: Ignore invalid files and continue batch processing
      Given a directory named "mixed_dir" containing:
        | filename    | content_type |
        | image1.jpg  | valid_image  |
        | notes.txt   | invalid_text |
      And the JoyCaption Beta One model is mocked to return "A detailed description"
      When we run the CLI with input "mixed_dir"
      Then the CLI shall exit with code 0
      And the stderr shall contain an error message about "notes.txt"
      And a caption file "image1.txt" shall be created adjacent to "image1.jpg"
      And no caption file "notes.txt" or "notes.txt.txt" shall be created

  Rule: When the user specifies a custom model ID, the joycaption-cli shall load the model from that ID.

    Scenario: Load a custom quantized model
      Given a valid image file named "test_image.jpg"
      And the model loader is configured to spy on the loaded model ID
      When we run the CLI using model ID "NeoChen1024/llama-joycaption-beta-one-hf-llava-FP8-Dynamic" with input "test_image.jpg"
      Then the CLI shall exit with code 0
      And the model loader shall have loaded "NeoChen1024/llama-joycaption-beta-one-hf-llava-FP8-Dynamic"

  Rule: When the user specifies GGUF and MMProj files, the joycaption-cli shall load the GGUF model using llama-cpp-python.

    Scenario: Caption an image using GGUF model
      Given a valid image file named "test_image.jpg"
      And the GGUF model loader is mocked to return "A GGUF generated caption"
      When we run the CLI using GGUF path "model.gguf" and MMProj path "mmproj.gguf" with input "test_image.jpg"
      Then the CLI shall exit with code 0
      And the stdout shall contain "A GGUF generated caption"
      And a caption file "test_image.txt" shall be created adjacent to "test_image.jpg"
      And the content of "test_image.txt" shall be "A GGUF generated caption"

  Rule: The joycaption package shall include compressed-tensors as a dependency.

    Scenario: Verify compressed-tensors dependency is importable
      When we import the package "compressed_tensors"
      Then the import of "compressed_tensors" shall succeed

  Rule: When the user specifies a prompt file, the joycaption-cli shall load the prompt from the specified file.

    Scenario: Caption an image using prompt from a file
      Given a valid image file named "test_image.jpg"
      And a text file named "my_prompt.txt" containing "A descriptive prompt from file."
      And the JoyCaption Beta One model is mocked to return "A cat sitting on a rug"
      When we run the CLI using prompt file "my_prompt.txt" with input "test_image.jpg"
      Then the CLI shall exit with code 0
      And the model or processor shall have been called with prompt "A descriptive prompt from file."

    Scenario: Prompt file overrides the default or explicit prompt
      Given a valid image file named "test_image.jpg"
      And a text file named "my_prompt.txt" containing "Prompt from file."
      And the JoyCaption Beta One model is mocked to return "A cat sitting on a rug"
      When we run the CLI using prompt "Prompt from CLI" and prompt file "my_prompt.txt" with input "test_image.jpg"
      Then the CLI shall exit with code 0
      And the model or processor shall have been called with prompt "Prompt from file."

  Rule: If the specified prompt file does not exist, then the joycaption-cli shall print an error and exit with code 1.

    Scenario: Handle a non-existent prompt file
      Given a valid image file named "test_image.jpg"
      When we run the CLI using prompt file "non_existent.txt" with input "test_image.jpg"
      Then the CLI shall exit with code 1
      And the stderr shall contain "Error: Prompt file 'non_existent.txt' does not exist."

  Rule: When the caption file for an image already exists, the joycaption-cli shall skip caption generation for that image.

    Scenario: Skip captioning a single image when caption file already exists
      Given a valid image file named "test_image.jpg"
      And a text file named "test_image.txt" containing "An existing caption"
      And the JoyCaption Beta One model is mocked to return "A new caption"
      When we run the CLI with input "test_image.jpg"
      Then the CLI shall exit with code 0
      And the content of "test_image.txt" shall be "An existing caption"
      And the model or processor shall not have been called

    Scenario: Skip captioning of already-captioned images during batch processing
      Given a directory named "batch_dir" containing:
        | filename    |
        | image1.jpg  |
        | image2.png  |
      And a text file named "batch_dir/image1.txt" containing "Existing caption for image 1"
      And the JoyCaption Beta One model is mocked to return "A new generated caption"
      When we run the CLI with input "batch_dir"
      Then the CLI shall exit with code 0
      And the content of "image1.txt" shall be "Existing caption for image 1"
      And a caption file "image2.txt" shall be created adjacent to "image2.png"
      And the content of "image2.txt" shall be "A new generated caption"

    Scenario: Skip captioning when caption file already exists in specified output directory
      Given a directory named "batch_dir" containing:
        | filename    |
        | image1.jpg  |
        | image2.png  |
      And a text file named "out_dir/image1.txt" containing "Output dir existing caption"
      And the JoyCaption Beta One model is mocked to return "A new generated caption"
      When we run the CLI using output dir "out_dir" with input "batch_dir"
      Then the CLI shall exit with code 0
      And the content of "image1.txt" shall be "Output dir existing caption"
      And a caption file "image2.txt" shall be created adjacent to "image2.png"
      And the content of "image2.txt" shall be "A new generated caption"
