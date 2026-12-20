
def remove_words(input_string, words_to_remove):
    # Split the input string into words
    words = input_string.split()

    # Remove unwanted words
    filtered_words = [word for word in words if word.lower() not in words_to_remove]

    # Join the remaining words back into a string
    result_string = ' '.join(filtered_words)

    return result_string


# #Example usage(For testing purpose only)
# input_string = "make a phone call to dad"
# words_to_remove = ['make' , 'a' , 'to' , 'phone' , 'call' , 'send' , 'message' , 'wahtsapp']

# result = remove_words(input_string , words_to_remove)
# print(result)