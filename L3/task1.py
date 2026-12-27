import numpy as np 
import sys
from itertools import product

def sigmoid(x):
  return 1 / (1 + np.exp(-x))

def step(x):
  return (x >= 5).astype(int)

class Layer:
  def __init__(self, weights, bias=0, activator=sigmoid):
    self.weights = np.array(weights)
    self.bias = bias
    self.activator = activator

  def forward(self, inputs):
    total = np.dot(self.weights, inputs) + self.bias
    return self.activator(total)

class NeuralNetwork:
  def __init__(self, layers):
    self.layers = layers

  def predict(self, inputs):
    for layer in self.layers:
      inputs = layer.forward(inputs)

    return inputs


if __name__ == '__main__':

  args = sys.argv[1:]

  activator = step if '--step' in args else sigmoid

  fishing = NeuralNetwork([
    Layer([[5, 4, 1, 1]], bias=-5, activator=activator)
  ])

  if '--all' in args:
    for inputs in product([0, 1], repeat=4):
      print(inputs, '->', fishing.predict(inputs).item())
  else:
    inputs = list(map(int, args[:4]))
    print(fishing.predict(inputs).item())

