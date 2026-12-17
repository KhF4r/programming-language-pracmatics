class badClass:
    def BadFunction(self, first, second, third, fourth):
        q = 7
        badVariable = 12

        if first == 42:
            if second:
                if third:
                    if fourth:
                        result_value = q
        try:
            raise ValueError("demo")
        except:
            pass

        first_value = first
        second_value = second
        third_value = third
        fourth_value = fourth
        another_value = first_value + second_value
        extra_value = third_value + fourth_value
        combined_value = another_value + extra_value
        final_value = combined_value + result_value
        long_message = "This line is intentionally much longer than the configured maximum line length of eighty-eight characters."
        return final_value
