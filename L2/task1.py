import numpy as np
import sys

class Neurain:

  def __init__(self, debug=False):

    self.debug = debug

    self.hidden_weights = np.array([
      [0.3, 0.3, 0.3, 0],
      [0, 0, 0, 1]
    ])

    self.output_weights = np.array([1, 1])

  @staticmethod
  def activate(x):
    return (x >= 0.5).astype(int)

  def predict(self, humidity, pressure, light, rain):

    inputs = np.array([
      humidity >= 80,
      pressure < 740,
      light < 2000, # в люксах
      rain
    ])

    hidden_sum = np.dot(self.hidden_weights, inputs)
    hidden = self.activate(hidden_sum)
    output_sum = np.dot(self.output_weights, hidden)

    if self.debug:
      print("Входные признаки:", inputs.tolist())
      print("Суммы скрытого слоя:", hidden_sum.round(2).tolist())
      print("Выходы скрытого слоя:", hidden.tolist())
      print("Сумма выходного слоя:", output_sum)

    return self.activate(output_sum)

    


if __name__ == "__main__":

  inputs = np.array(list(map(int, sys.argv[1:5])))

  network = Neurain(debug='--debug' in sys.argv)

  print(network.predict(*inputs))