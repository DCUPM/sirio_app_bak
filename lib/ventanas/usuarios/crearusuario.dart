import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'dart:convert';
import 'dart:math';
import 'package:http/http.dart' as http;
import '../../constants/constants.dart' as cst;
import '../../api/hivebox/hive_box_api.dart' as hb;

class CrearUsuario extends StatefulWidget {
  @override
  _CrearUsuarioState createState() => _CrearUsuarioState();
}

class _CrearUsuarioState extends State<CrearUsuario> {
  final _formKey = GlobalKey<FormState>();
  final TextEditingController _nombreController = TextEditingController();
  final TextEditingController _apellidosController = TextEditingController();
  final TextEditingController _dniController = TextEditingController();
  final TextEditingController _fechaNacimientoController = TextEditingController();
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _passwordController = TextEditingController();
  final TextEditingController _confirmPasswordController = TextEditingController();
  String _hogar = "1";
  String _rol = "Alumno";

  String _generateRandomUsername() {
    const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    final random = Random();
    final threeLetters = List.generate(3, (_) => letters[random.nextInt(letters.length)]).join();
    final twoNumbers = List.generate(2, (_) => random.nextInt(10)).join();
    return '$threeLetters$twoNumbers';
  }

  Future<void> _selectDate(BuildContext context, TextEditingController controller) async {
    DateTime? pickedDate = await showDatePicker(
      context: context,
      initialDate: DateTime.now(),
      firstDate: DateTime(1900),
      lastDate: DateTime(2100),
    );
    if (pickedDate != null) {
      setState(() {
        controller.text = DateFormat('yyyy-MM-dd').format(pickedDate);
      });
    }
  }

  Future<void> _crearUsuario() async {
    if (!_formKey.currentState!.validate()) {
      return;
    }

    final Map<String, dynamic> userData = {
      "username": _generateRandomUsername(),
      "email": _emailController.text,
      "password1": _passwordController.text,
      "password2": _confirmPasswordController.text,
      "profile": {
        "nombre": _nombreController.text,
        "apellidos": _apellidosController.text,
        "dni_nie_pasaporte": _dniController.text,
        "fecha_nacimiento": _fechaNacimientoController.text.isNotEmpty
            ? _fechaNacimientoController.text
            : null,
        "hogar": int.parse(_hogar),
        "tipo": _rol == "Alumno" ? 0 : 1,
      }
    };
    String jsonBody = jsonEncode(userData);
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }

      final url = Uri.parse(cst.uriRegisterUser);
      final response = await http.post(
        url,
        headers: {
          cst.authHeader: '${cst.authTokenType} $token',
          'Content-Type': 'application/json',
        },
        body: jsonBody,
      );

      if (response.statusCode == 201) {
        showDialog(
          context: context,
          builder: (BuildContext context) {
            return AlertDialog(
              title: Center(
                child: Text(
                  'Éxito',
                  style: TextStyle(
                    fontFamily: 'Poppins',
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                    color: Color(0xff2d3f69),
                  ),
                ),
              ),
              content: Text(
                'Usuario creado con éxito',
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontSize: 16,
                  fontWeight: FontWeight.w300,
                  color: Colors.black,
                ),
              ),
              actions: [
                TextButton(
                  onPressed: () {
                    Navigator.of(context).pop();
                    Navigator.of(context).pop();
                  },
                  child: Text(
                    'Aceptar',
                    style: TextStyle(
                      fontFamily: 'Poppins',
                      color: Color(0xff2d3f69),
                    ),
                  ),
                ),
              ],
            );
          },
        );
      } else {
        _handleError(response.body);
      }
    } catch (e) {
      showDialog(
        context: context,
        builder: (BuildContext context) {
          return AlertDialog(
            title: Text('Error'),
            content: Text('Error: $e'),
            actions: [
              TextButton(
                onPressed: () {
                  Navigator.of(context).pop();
                },
                child: Text('Aceptar'),
              ),
            ],
          );
        },
      );
    }
  }

  void _handleError(String responseBody) {
    try {
      final errorData = jsonDecode(responseBody);
      if (errorData is Map && errorData.containsKey('error')) {
        final errors = errorData['error'];
        List<String> errorMessages = [];

        if (errors is Map) {
          if (errors.containsKey('email') && errors['email'] is List) {
            for (var emailError in errors['email']) {
              if (emailError == 'Enter a valid email address.') {
                errorMessages.add('Introduce una dirección de correo válida');
              }
            }
          }

          if (errors.containsKey('password1') && errors['password1'] is List ) {
            for (var passwordError in errors['password1']) {
              if (passwordError == 'This password is too short. It must contain at least 8 characters.') {
                errorMessages.add('- La contraseña es muy corta, debe contener al menos 8 caracteres');
              } else if (passwordError == 'This password is too common.') {
                errorMessages.add('- La contraseña es muy común');
              } else if (passwordError == 'This password is entirely numeric.') {
                errorMessages.add('- La contraseña solamente contiene caracteres numéricos');
              }
            }
          }
          if (errors.containsKey('non_field_errors') && errors['non_field_errors'] is List ) {
            for (var passwordError in errors['non_field_errors']) {
              if (passwordError == 'The password is too similar to the email address.') {
                errorMessages.add('La contraseña es muy similar a la dirección de correo electrónico');
              } else if (passwordError == 'The two password fields didn\'t match.') {
                errorMessages.add('Las contraseñas no coinciden');
              }
            }
          }
        } else if (errors == 'NIF/DNI is required.') {
          errorMessages.add('Por favor, introduce un DNI/NIE');
        } else if (errors == 'Invalid NIF/DNI format.') {
          errorMessages.add('DNI inválido.\nPor favor, introduzca un DNI válido');
        } else if (errors == 'NIF/DNI contains invalid characters.') {
          errorMessages.add('El DNI contiene caracteres inválidos.\nPor favor, introduzca un DNI válido');
        } else if (errors == 'Invalid NIF/DNI control letter.') {
          errorMessages.add('El DNI contiene una letra de control inválida.\nPor favor, introduzca un DNI válido');
        }
        if (errorMessages.isNotEmpty) {
          showDialog(
            context: context,
            builder: (BuildContext context) {
              return AlertDialog(
                title: Center(
                  child: Text(
                    'Error',
                    style: TextStyle(
                      fontFamily: 'Poppins',
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                      color: Color(0xff2d3f69),
                    ),
                  ),
                ),
                content: SingleChildScrollView(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: errorMessages.map((message) {
                      return Text(
                        message,
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          fontFamily: 'Poppins',
                          fontSize: 16,
                          fontWeight: FontWeight.w300,
                          color: Colors.black,
                        ),
                      );
                    }).toList(),
                  ),
                ),
                actions: [
                  TextButton(
                    onPressed: () {
                      Navigator.of(context).pop();
                    },
                    child: Text(
                      'Aceptar',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        color: Color(0xff2d3f69),
                      ),
                    ),
                  ),
                ],
              );
            },
          );
        }
      }
    } catch (e) {
      showDialog(
        context: context,
        builder: (BuildContext context) {
          return AlertDialog(
            title: Text('Error'),
            content: Text('Error al procesar la respuesta del servidor: $e'),
            actions: [
              TextButton(
                onPressed: () {
                  Navigator.of(context).pop();
                },
                child: Text('Aceptar'),
              ),
            ],
          );
        },
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Añadir usuario',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
        color: Colors.white,
        ),
      ),
      body: ListView(
        padding: EdgeInsets.all(16.0),
        children: <Widget>[
          Form(
            key: _formKey,
            child: Column(
              children: [
                _buildTextField("Nombre", _nombreController, true),
                _buildTextField("Apellidos", _apellidosController, true),
                _buildTextField("DNI/NIF", _dniController, true),
                _buildDateField("Fecha de nacimiento", _fechaNacimientoController, true),
                _buildDropdownField("Hogar", _hogar, ["1"], (value) {
                  setState(() {
                    _hogar = value!;
                  });
                }),
                _buildDropdownFieldRol(),
                _buildTextField("Email", _emailController, true),
                _buildPasswordField("Contraseña", _passwordController, true),
                _buildPasswordField("Confirmar contraseña", _confirmPasswordController, true),
                SizedBox(height: 30),
                ElevatedButton(
                  onPressed: _crearUsuario,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xff2d3f69),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                    minimumSize: Size(double.infinity, 50),
                  ),
                  child: Text(
                    'Crear usuario',
                    style: TextStyle(
                      fontFamily: 'PoppinsLight',
                      color: Colors.white,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildTextField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, ingrese ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }

  Widget _buildPasswordField(String label, TextEditingController controller, bool isRequired) {
    ValueNotifier<bool> _obscureText = ValueNotifier<bool>(true);

    return ValueListenableBuilder<bool>(
      valueListenable: _obscureText,
      builder: (context, obscure, child) {
        return TextFormField(
          controller: controller,
          obscureText: obscure,
          decoration: InputDecoration(
            labelText: label,
            labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
            suffixIcon: IconButton(
              icon: Icon(
                obscure ? Icons.visibility_off : Icons.visibility,
                color: Color(0xff2d3f69),
              ),
              onPressed: () {
                _obscureText.value = !obscure;
              },
            ),
          ),
          validator: (value) {
            if (isRequired && (value == null || value.isEmpty)) {
              return 'Por favor, ingrese ${label.toLowerCase()}';
            }
            return null;
          },
        );
      },
    );
  }

  Widget _buildDateField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      readOnly: true,
      onTap: () => _selectDate(context, controller),
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, seleccione ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }

  Widget _buildDropdownField(String label, String value, List<String> items, void Function(String?)? onChanged) {
    return DropdownButtonFormField<String>(
      value: value,
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      onChanged: onChanged,
      items: items.map((item) {
        return DropdownMenuItem(
          child: Text(item),
          value: item,
        );
      }).toList(),
    );
  }

  Widget _buildDropdownFieldRol() {
    return DropdownButtonFormField<String>(
      value: _rol,
      decoration: InputDecoration(
        labelText: "Rol",
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      onChanged: (String? newValue) {
        setState(() {
          _rol = newValue!;
        });
      },
      items: ["Alumno", "Profesor"].map((item) {
        return DropdownMenuItem(
          child: Text(item),
          value: item,
        );
      }).toList(),
    );
  }
}