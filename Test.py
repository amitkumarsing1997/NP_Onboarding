#
# class BankAccount:
#
#     def __init__(self, account, name, balance=0):
#         self.account = account
#         self.name = name
#         self.balance = balance
#
#     def deposit(self, amount):
#         self.balance += amount
#
#     def withdraw(self, amount):
#         self.balance -= amount
#
#     def transfer(self, other_acc, amount):
#         self.balance -= amount
#         other_acc.balance += amount
#
#     def get_info(self):
#         print('-'*25)
#         print('Account no:', self.account)
#         print('Name:', self.name)
#         print('Balance:', self.balance)
#         print('-' * 25)
#
#
# # accounts = {
# #     1: BankAccount(1, 'Ronak', 100),
# #     2: BankAccount(2, 'Mac', 200)
# # }
#
# ronak = BankAccount(1, 'Ronak', 100)
# print(ronak.balance)
# ronak.deposit(500)
# print(ronak.balance)
# ronak.withdraw(150)
# print(ronak.balance)
# # while True:
# #
# #     acc = int(input('Enter Account no.'))
# #     typ = int(input('1: Deposit, 2:Withdraw, 3:Transfer, 4:Get Balance1'))
# #     amount = int(input('Enter Amount'))
# #
# #     if typ == 1:
# #         accounts[acc].deposit(amount)
# #     elif typ == 2:
# #         accounts[acc].withdraw(amount)
# #     elif typ == 3:
# #         to_acc = int(input('Enter recipient account no.'))
# #         accounts[acc].transfer(accounts[to_acc], amount)
# #
# #     accounts[acc].get_info()
#
#


class Cat:
    def speak(self):
        print('meow')

class Dog:
    def speak(self):
        print('bhow')

Cat().speak()
Dog().speak()

