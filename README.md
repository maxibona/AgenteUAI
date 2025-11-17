# Bedel Agent - AWS Bedrock AgentCore Runtime

Un agente IA basado en Amazon Bedrock AgentCore que permite interactuar con servicios de AWS de forma inteligente y automatizada.

## 🚀 Características

- **Integración con Bedrock**: Utiliza modelos de lenguaje de Amazon Bedrock
- **AgentCore Runtime**: Deployment seguro y escalable en AWS
- **Guardrails**: Políticas de seguridad y filtrado de contenido
- **IAM Integrado**: Control granular de permisos con roles de ejecución
- **Toolkit Modular**: Herramientas extensibles para acciones del agente

## 📋 Requisitos Previos

- Python 3.9+
- Cuenta de AWS con acceso a Bedrock
- AWS CLI configurado
- `uv` (package manager de Python)

## 🛠️ Instalación

1. **Clona el repositorio**
   ```bash
   git clone <repository-url>
   cd UAI
   ```

2. **Configura el entorno virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

3. **Instala dependencias**
   ```bash
   uv pip install -r deployment/requirements.txt
   ```

4. **Configura credenciales de AWS**
   ```bash
   aws configure
   ```

## 📁 Estructura del Proyecto

```
UAI/
├── __init__.py
├── prepare_agent.py          # Script de preparación del agente
├── datos.txt                 # Archivo de configuración/datos
├── deployment/
│   ├── requirements.txt      # Dependencias de runtime
│   ├── invoke.py            # Punto de entrada del agente
│   └── Bedel_agent/
│       ├── __init__.py
│       ├── Bedel.py         # Lógica principal del agente
│       └── config.py        # Configuración del agente
└── README.md
```

## ⚙️ Preparación e Implementación

### 1. Preparar el Agente

Ejecuta el script de preparación para crear el rol IAM y configurar la estructura de deployment:

```bash
python prepare_agent.py --source-dir ./Bedel_agent --region us-east-1
```

**Opciones:**
- `--source-dir`: Directorio fuente del agente (por defecto: `../Bedel_agent`)
- `--region`: Región de AWS (por defecto: región configurada por defecto)

Este script:
- ✓ Crea un directorio de deployment con los archivos del agente
- ✓ Crea un rol IAM con permisos de AgentCore
- ✓ Genera el comando de configuración necesario

### 2. Configurar el Agente

Una vez preparado, sigue las instrucciones del script para ejecutar:

```bash
uv run agentcore configure --entrypoint <deployment_path>/invoke.py \
  --name Bedel \
  --execution-role <role_arn> \
  --requirements-file <deployment_path>/requirements.txt \
  --region us-east-1
```

### 3. Lanzar el Agente

```bash
uv run agentcore launch
```

### 4. Probar el Agente

```bash
uv run agentcore invoke '{"prompt": "Your test query here"}'
```

## 🔐 Configuración de Permisos (IAM)

El rol de ejecución (`AgentCoreRole-Bedel`) incluye permisos para:

- **Bedrock**: Invocar modelos y guardrails
- **ECR**: Acceso a imágenes de contenedor
- **CloudWatch Logs**: Registro de ejecución
- **X-Ray**: Trazabilidad distribuida
- **Guardrails**: Crear, actualizar y aplicar guardrails
- **Automated Reasoning**: Validación lógica de respuestas

### Acciones IAM Incluidas

```json
{
  "BedrockPermissions": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
  "GuardrailsManagement": [
    "bedrock:CreateGuardrail",
    "bedrock:CreateGuardrailVersion",
    "bedrock:GetGuardrail",
    "bedrock:ListGuardrails",
    "bedrock:UpdateGuardrail",
    "bedrock:DeleteGuardrail",
    "bedrock:ApplyGuardrail"
  ],
  "AutomatedReasoning": [
    "bedrock:CreateAutomatedReasoningPolicy",
    "bedrock:CreateAutomatedReasoningPolicyVersion",
    "bedrock:InvokeAutomatedReasoningPolicy"
  ]
}
```

## 🔧 Configuración del Agente

Edita `Bedel_agent/config.py` para personalizar:

- Modelos de Bedrock a usar
- Guardrails y políticas de seguridad
- Herramientas y acciones disponibles
- Comportamiento y límites del agente

## 📝 Desarrollo

### Estructura del Código

- **`Bedel.py`**: Clase principal del agente con lógica de orquestación
- **`config.py`**: Configuración centralizada (modelos, guardrails, parámetros)
- **`invoke.py`**: Handler de entrada para AgentCore Runtime

### Agregar Nuevas Herramientas

1. Define la herramienta en una clase compatible con `bedrock-agentcore-starter-toolkit`
2. Registra en la configuración del agente
3. Implementa la lógica en `Bedel.py`

### Extender Guardrails

Modifica `config.py` para añadir nuevas políticas de seguridad:

```python
guardrail_config = {
    "denied_topics": ["topic1", "topic2"],
    "word_filters": ["word1", "word2"],
    "content_filters": {"violence": "HIGH", "hate": "MEDIUM"}
}
```

## 🚨 Troubleshooting

### Problema: "Access Denied" en IAM
**Solución**: Verifica que tu usuario de AWS tenga permisos para:
- `iam:CreateRole`
- `iam:PutRolePolicy`
- `bedrock:*` (o los permisos específicos necesarios)

### Problema: "Bedrock model not found"
**Solución**: Verifica que el modelo esté disponible en tu región de AWS

### Problema: Logs no aparecen
**Solución**: Comprueba que el rol tiene permisos en CloudWatch Logs:
- `logs:CreateLogGroup`
- `logs:CreateLogStream`
- `logs:PutLogEvents`

## 📚 Recursos Adicionales

- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Bedrock AgentCore Runtime](https://github.com/awslabs/amazon-bedrock-agentcore-samples)
- [IAM Best Practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [Bedrock Guardrails Guide](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html)

## 📄 Licencia

Este proyecto está bajo licencia MIT. Ver `LICENSE` para más detalles.

## 👤 Autor

Desarrollado como parte del proyecto Agente UAI.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

---

**Nota**: Asegúrate de configurar tus credenciales de AWS de forma segura y nunca commits credenciales o secretos en el repositorio.
