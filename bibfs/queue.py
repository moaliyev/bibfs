class ArrayQueue:
    """FIFO queue on a circular array that doubles when full."""

    def __init__(self):
        self.data = [None] * 16
        self.head = 0
        self.size = 0

    def __len__(self):
        return self.size

    def enqueue(self, x):
        if self.size == len(self.data):
            old = self.data
            self.data = [old[(self.head + i) % self.size] for i in range(self.size)] + [
                None
            ] * self.size
            self.head = 0
        self.data[(self.head + self.size) % len(self.data)] = x
        self.size += 1

    def dequeue(self):
        if self.size == 0:
            raise IndexError("dequeue from empty queue")
        x = self.data[self.head]
        self.data[self.head] = None
        self.head = (self.head + 1) % len(self.data)
        self.size -= 1
        return x
