import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# 1. Загрузка и предобработка данных
iris = load_iris()
X, y = iris.data, iris.target

# Разделение на обучающую и тестовую выборки (80% / 20%)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Масштабирование признаков для стабильного обучения нейросети
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# Конвертация данных в тензоры PyTorch
X_train = torch.FloatTensor(X_train)
X_test = torch.FloatTensor(X_test)
y_train = torch.LongTensor(y_train)
y_test = torch.LongTensor(y_test)

# 2. Архитектура нейронной сети
class IrisNet(nn.Module):
    def __init__(self):
        super(IrisNet, self).__init__()
        # Входной слой: 4 признака (длина/ширина чашелистика и лепестка)
        # Скрытый слой: 16 нейронов
        self.fc1 = nn.Linear(4, 16)
        self.act = nn.ReLU()
        # Выходной слой: 3 нейрона (по одному на каждый класс ириса)
        self.fc2 = nn.Linear(16, 3)
        
    def forward(self, x):
        x = self.fc1(x)
        x = self.act(x)
        x = self.fc2(x)
        return x

model = IrisNet()

# 3. Функция потерь и оптимизатор
criterion = nn.CrossEntropyLoss() # Кросс-энтропия для мультиклассовой классификации
optimizer = optim.Adam(model.parameters(), lr=0.01)

# 4. Обучение модели
epochs = 100
for epoch in range(epochs):
    model.train()
    optimizer.zero_grad()      # Сброс градиентов
    outputs = model(X_train)   # Прямой проход
    loss = criterion(outputs, y_train) # Расчет ошибки
    loss.backward()            # Обратное распространение ошибки
    optimizer.step()           # Обновление весов

# 5. Проверка точности на тестовых данных
model.eval()
with torch.no_grad():
    test_outputs = model(X_test)
    _, predicted = torch.max(test_outputs, 1)
    accuracy = (predicted == y_test).sum().item() / y_test.size(0)

print(# Модель успешно обучена
    f"Точность модели на тестовой выборке: {accuracy * 100:.2f}%"
)