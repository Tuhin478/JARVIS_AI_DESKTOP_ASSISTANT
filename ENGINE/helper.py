
# Removes unwanted words from a command so only the important part is left.
# Example: "make a phone call to dad" -> "dad" (the contact name)
def remove_words(input_string, words_to_remove):
    # Split the input string into a list of words (splits on spaces)
    words = input_string.split()

    # Keep only the words that are NOT in words_to_remove.
    # word.lower() makes the check case-insensitive, so "Call" and "call" both match.
    filtered_words = [word for word in words if word.lower() not in words_to_remove]

    # Join the remaining words back into a single string, separated by spaces
    result_string = ' '.join(filtered_words)

    # Return the cleaned string
    return result_string


# Example usage (for testing purposes only)
# input_string = "make a phone call to dad"
# words_to_remove = ['make' , 'a' , 'to' , 'phone' , 'call' , 'send' , 'message' , 'wahtsapp']

# result = remove_words(input_string , words_to_remove)
# print(result)