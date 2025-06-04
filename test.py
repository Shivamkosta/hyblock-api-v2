# import sys
#
# a = [1,2,3]
#
# print(sys.getrefcount(a))
# import gc
#
# a = [1, 2, 3]
# del a
# print("===>",gc.collect() )
#
# import tracemalloc
#
# tracemalloc.start()
# print("start: ", tracemalloc.get_traced_memory())
# a = [i for i in range(10000)]
# print("---->>",tracemalloc.get_traced_memory())

# tracemalloc.stop()

# import threading
# import time
#
# def task(name):
#     print(f"Starting {name}")
#     time.sleep(2)
#     print(f"Finished {name}")
#
# thread1 = threading.Thread(target=task, args=("Task 1",))
# thread2 = threading.Thread(target=task, args=("Task 2",))
#
# thread1.start()
# thread2.start()

from multiprocessing import Process

def task(name):
    print(f"Processing {name}")

p1 = Process(target=task, args=("Task A",))
p2 = Process(target=task, args=("Task B",))

p1.start()
p2.start()


