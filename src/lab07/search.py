def linear_search(nums, x):
    for i in range(len(nums)):
        if nums[i] == x:
            return i
    else: return -1

def binary_search(sorted_nums, x):
    lo,hi = 0, len(sorted_nums) - 1
    while lo <= hi:
        mid = (lo+hi)//2
        if sorted_nums[mid] == x: return mid
        elif x > sorted_nums[mid]: 
            lo = mid +1
        elif x < sorted_nums[mid]:
            hi = mid -1
    return -1

def two_sum_brute(nums, target):
    for i in range(len(nums)-1):
        x = target - nums[i]
        for j in range(i+1,len(nums)):
            if nums[j] == x: return (i,j)
    return None 

def two_sum_fast(nums, target):
    f = {}
    for i in range(len(nums)):
        x = target - nums[i]
        if x in f: return f[x],i
        else: f[nums[i]] = i
    return None 

assert two_sum_brute([2,7,11,15], 9) == two_sum_fast([2,7,11,15], 9)