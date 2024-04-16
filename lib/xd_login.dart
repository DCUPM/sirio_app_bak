import 'package:flutter/material.dart';

class LoginScreen extends StatefulWidget {
  @override
  _LoginScreenState createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  bool _obscureText = true;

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
                      Column(
                        children: [
                          Align(
                            alignment: Alignment.centerLeft,
                            child: Text(
                              'Iniciar sesión',
                              style: TextStyle(
                                fontFamily: 'PoppinsLight',
                                color: const Color(0xff2d3f69),
                                fontSize: 24,
                              ),
                            ),
                          ),
                          SizedBox(height: 20),
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              Expanded(
                                child: Column(
                                  children: [
                                    Container(
                                      decoration: BoxDecoration(
                                        color: const Color(0xfff5f5f5),
                                        borderRadius:
                                            BorderRadius.circular(17.0),
                                      ),
                                      child: Padding(
                                        padding: EdgeInsets.symmetric(
                                            horizontal: 10, vertical: 8),
                                        child: TextField(
                                          decoration: InputDecoration(
                                            labelText: 'Usuario',
                                            labelStyle: TextStyle(
                                                fontFamily: 'PoppinsLight'),
                                            prefixIcon: Icon(Icons.person),
                                            border: InputBorder.none,
                                          ),
                                        ),
                                      ),
                                    ),
                                    SizedBox(height: 20),
                                    Container(
                                      decoration: BoxDecoration(
                                        color: const Color(0xfff5f5f5),
                                        borderRadius:
                                            BorderRadius.circular(17.0),
                                      ),
                                      child: Padding(
                                        padding: EdgeInsets.symmetric(
                                            horizontal: 10, vertical: 8),
                                        child: TextField(
                                          decoration: InputDecoration(
                                            labelText: 'Contraseña',
                                            labelStyle: TextStyle(
                                                fontFamily: 'PoppinsLight'),
                                            prefixIcon: Icon(Icons.lock),
                                            border: InputBorder.none,
                                            suffixIcon: Material(
                                              color: Colors.transparent,
                                              child: InkWell(
                                                onTap: () {
                                                  setState(() {
                                                    _obscureText =
                                                        !_obscureText;
                                                  });
                                                },
                                                child: Icon(
                                                  _obscureText
                                                      ? Icons.visibility_off
                                                      : Icons.visibility,
                                                  color: Colors.grey,
                                                ),
                                              ),
                                            ),
                                          ),
                                          obscureText: _obscureText,
                                        ),
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                          SizedBox(height: 30),
                          ElevatedButton(
                            onPressed: () {
                              // Navigate to the "Inicio" window.
                              Navigator.pushNamed(context, '/inicio');
                            },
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
                          ),
                        ],
                      ),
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
}
