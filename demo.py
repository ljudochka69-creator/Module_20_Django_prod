from functools import cache

@cache
def factorial(n: int) -> int:
    if n < 0:
        raise ValueError("factorial не определён для отрицательных чисел")
    if n == 0 or n == 1:
        return 1
    return n * factorial(n - 1)

def main():
    print(factorial(5))   # 120
    print(factorial(10))  # 3628800
    print(factorial(7))

if __name__ == "__main__":
    main()