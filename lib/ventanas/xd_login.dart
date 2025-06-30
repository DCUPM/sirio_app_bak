import 'package:flutter/material.dart';
import '../api/auth/user_api.dart' as login_api;

class LoginScreen extends StatefulWidget {
  @override
  _LoginScreenState createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  late String _username, _password;
  String? _errorMessage; // Variable para el mensaje de error
  bool _obscureText = true; // Control de visibilidad de la contraseña

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SingleChildScrollView(
        child: LayoutBuilder(
          builder: (context, constraints) {
            return Container(
              padding: EdgeInsets.all(20),
              child: Stack(
                children: [
                  Positioned(
                    top: 75,
                    right: 1,
                    left: 1,
                    child: Image.asset(
                      'assets/images/logo.png',
                      width: 400,
                      height: 200,
                    ),
                  ),
                  Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      SizedBox(height: 330),
                      _buildLoginForm(),
                    ],
                  ),
                ],
              ),
            );
          },
        ),
      ),
    );
  }

  Widget _buildLoginForm() {
    return Form(
      key: _formKey,
      child: Column(
        children: [
          _buildUsernameField(),
          SizedBox(height: 20),
          _buildPasswordField(),
          if (_errorMessage != null) // Mostrar mensaje de error si existe
            Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: Text(
                _errorMessage!,
                style: TextStyle(color: Colors.red, fontFamily: 'PoppinsLight'),
              ),
            ),
          SizedBox(height: 20),
          _buildLoginButton(),
        ],
      ),
    );
  }

  Widget _buildUsernameField() {
    return Container(
      decoration: BoxDecoration(
        color: const Color(0xfff5f5f5),
        borderRadius: BorderRadius.circular(17.0),
      ),
      child: Padding(
        padding: EdgeInsets.symmetric(horizontal: 10, vertical: 8),
        child: TextFormField(
          decoration: InputDecoration(
            labelText: 'Usuario',
            labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
            prefixIcon: Icon(Icons.person),
            border: InputBorder.none,
          ),
          validator: (value) {
            if (value?.isEmpty ?? true) {
              return 'Por favor, ingresa tu usuario';
            }
            return null;
          },
          onSaved: (value) => _username = value!,
        ),
      ),
    );
  }

  Widget _buildPasswordField() {
    return Container(
      decoration: BoxDecoration(
        color: const Color(0xfff5f5f5),
        borderRadius: BorderRadius.circular(17.0),
      ),
      child: Padding(
        padding: EdgeInsets.symmetric(horizontal: 10, vertical: 8),
        child: TextFormField(
          decoration: InputDecoration(
            labelText: 'Contraseña',
            labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
            prefixIcon: Icon(Icons.lock),
            border: InputBorder.none,
            suffixIcon: _buildPasswordVisibilityIcon(),
          ),
          obscureText: _obscureText,
          validator: (value) {
            if (value == null || value.isEmpty) {
              return 'Por favor, ingresa tu contraseña';
            }
            return null;
          },
          onSaved: (value) => _password = value ?? '',
        ),
      ),
    );
  }

  Widget _buildPasswordVisibilityIcon() {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: () {
          setState(() {
            _obscureText = !_obscureText;
          });
        },
        child: Icon(
          _obscureText ? Icons.visibility_off : Icons.visibility,
          color: Colors.grey,
        ),
      ),
    );
  }

  Widget _buildLoginButton() {
    return ElevatedButton(
      onPressed: _login,
      style: ElevatedButton.styleFrom(
        backgroundColor: const Color(0xff2d3f69),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(17.0),
        ),
        minimumSize: Size(double.infinity, 50),
      ),
      child: Text(
        'Entrar',
        style: TextStyle(
          fontFamily: 'PoppinsLight',
          color: Colors.white,
        ),
      ),
    );
  }

  Future<void> _login() async {
    int statusCode = -1;
    if (_formKey.currentState!.validate()) {
      _formKey.currentState!.save();
      try {
        statusCode = await login_api.userLogin(_username, _password) as int;
        if (statusCode == 200) {
          // Credenciales correctas
          Navigator.pushNamed(context, '/inicio');
          setState(() {
            _errorMessage = null; // Limpiar mensaje de error
          });
        } else {
          // Credenciales incorrectas
          setState(() {
            _errorMessage = 'Usuario o contraseña incorrectos.';
          });
        }
      } catch (e) {
        // Error en la solicitud
        setState(() {
          _errorMessage = 'Error al conectar con el servidor.';
        });
      }
    }
  }
}